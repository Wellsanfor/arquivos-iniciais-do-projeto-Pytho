import functools
import asyncio
from typing import List  # Adicionado para resolver NameError: List
from celery import Task as BaseTask

def memoize_task(func):
    """Decorador para cachear resultados de métodos assíncronos."""
    cache = {}

    @functools.wraps(func)
    async def wrapper(self, *args, **kwargs):
        # Usamos o estado da tarefa como chave do cache
        state_key = str(getattr(self, 'data', 'no-data'))
        
        if state_key in cache:
            print(f"  [Cache] Recuperando resultado para {state_key}...")
            return cache[state_key]
        
        result = await func(self, *args, **kwargs)
        cache[state_key] = result
        return result
    return wrapper

# Aplicando na classe
class ComputeTask(BaseTask):
    def __init__(self, data: List[int]):
        self.data = data
        # Inicializa a classe pai se necessário
        super().__init__()

    @memoize_task
    async def run(self):
        # asyncio.to_thread exige o import do asyncio
        result = await asyncio.to_thread(sum, [x**2 for x in self.data])
        return f"Soma: {result}"


async def main():
    # 1. Criamos a tarefa com alguns dados
    task = ComputeTask(data=[1, 2, 3, 4, 5])

    print("--- Primeira execução (deve calcular) ---")
    res1 = await task.run()
    print(res1)

    print("\n--- Segunda execução (deve vir do CACHE) ---")
    # Note que o 'print' dentro do decorador deve aparecer aqui
    res2 = await task.run()
    print(res2)

    # 3. Testando com dados diferentes para ver se o cache separa as chaves
    print("\n--- Terceira execução (dados novos, deve calcular) ---")
    task.data = [10, 20]
    res3 = await task.run()
    print(res3)

# Executa o loop de teste
if __name__ == "__main__":
    asyncio.run(main())


