import math

from discord.ext.commands import Bot, Cog, command, Context
from logging import DEBUG, ERROR, INFO, WARN
from lib import logging as mylogging
from multiprocessing import Pool
from time import time

def log(message: str, level: int = DEBUG):
    mylogging.log(message, "MathCog", level)



def is_even(n: int): return True if not (n & 1) else False

def is_prime(n: int) -> tuple:
    start: float = time()
    elapsed: float = lambda: time() - start

    if n <= 1:
        return (False, None, elapsed())
    if n <= 3:
        return (True, None, elapsed())
    if is_even(n):
        return (False, 2, elapsed())
    if n % 3 == 0:
        return (False, 3, elapsed())
    if n % 5 == 0 and n != 5:
        return (False, 5, elapsed())

    for i in range(5, int(math.isqrt(n)) + 1, 6):
        if n % i == 0:
            return (False, i, elapsed())
        if n % (i + 2) == 0:
            return (False, i + 2, elapsed())
    return (True, None, elapsed())


class MathCog(Cog):

    def __init__(self, bot: Bot):
        log("Initializing.")
        self._bot: Bot = bot
        self.__cog_name__ = "MathCog"
        self._last_member = None
        log("Initialization complete.")



    @command(name = "collatz")
    async def collatz_handler(self, ctx: Context, number: int = 0):
        """
            Tests a given number against the collatz conjecture. 100000 maximum iterations.
        """

        # Handle less than 1
        if number < 1:
            await ctx.reply("Please provide a positive integer.")
            return

        # Returns next number in sequence
        def next(n: int):
            if n == 1: return False
            if n & 1: return n * 3 + 1
            return n // 2

        timeout: int = 100000 # Maximum allowable iterations
        iter: int = 0 # Iteration counter

        # Perform and time the calculations
        start_time: float = time()
        while number and iter <= timeout:
            number = next(number)
            iter = iter + 1
        end_time: float = time()

        elapsed_time_ms: int = (end_time - start_time) * 1000

        if iter > timeout:
            await ctx.reply(f"I am unable to complete this calculation. Process exceeded {timeout} iterations.")
            return

        if elapsed_time_ms < 1:
            await ctx.reply(f"Your number resolves to 1 in **{iter - 1}** iterations. Took ~**{(elapsed_time_ms * 1000):.2f}**μs.")
        else:
            await ctx.reply(f"Your number resolves to 1 in **{iter - 1}** iterations. Took ~**{elapsed_time_ms:.2f}**ms.") 


    @command(name = "prime")
    async def prime_handler(self, ctx: Context, num: int = 0):
        """
            Lets you know if a specified number is prime or not.
        """


        if num < 1:
            await ctx.reply("Please enter a positive integer.")
        else:
            try:
                pool = Pool(processes = 1)
                async_result = pool.apply_async(is_prime, (num,))
                result: tuple = async_result.get(timeout = 20)

                elapsed = result[2]
                if elapsed < .001:
                    elapsed = f"{(elapsed * 1000000):.6f}μs"
                elif elapsed < 1:
                    elapsed = f"{(elapsed * 1000):.6f}ms"
                else:
                    elapsed = f"{elapsed:.6f}s"

                await ctx.reply((f"Your number is prime! Confirmed in {elapsed}." if result[0] else f"Your number is not prime. Evenly divided by {result[1]} in {elapsed}."))
            except Exception as e:
                await ctx.reply(f"Timed out (probably).")
                return



    @command(name = "eval")
    async def eval_handler(self, ctx: Context, *, args):
        """
            Evaluates basic mathematical equations represented in string format.
        """

        try:
            import multiprocessing
            pool = multiprocessing.Pool(processes=1)
            async_result = pool.apply_async(eval, (args,))
            result = async_result.get(timeout = 4)
            await ctx.reply(result)
        except ZeroDivisionError:
            await ctx.reply("Cannot divide by zero!")
        except NameError:
            await ctx.reply("Make sure to only use numeric and operational characters.")
        except ValueError:
            await ctx.reply("An error occurred. Your result may be too large.")
        except TimeoutError:
            await ctx.reply("The calculation took too long.")




async def setup(bot: Bot):
    await bot.add_cog(MathCog(bot))
