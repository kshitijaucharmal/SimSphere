from dotenv import load_dotenv
import google.generativeai as genai
import os

import discord
from discord.ext import commands
import random

load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_APPLICATION_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

description = """An example bot to showcase the discord.ext.commands extension
module.

There are a number of utility commands being showcased here."""

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='?', description=description, intents=intents)


@bot.event
async def on_ready():
    # Tell the type checker that User is filled up at this point
    assert bot.user is not None

    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')


@bot.command()
async def add(ctx, left: int, right: int):
    """Adds two numbers together."""
    await ctx.send(left + right)

async def split_and_send(ctx, text: str, max_length: int = 1900):
    """Split long text into multiple Discord messages"""
    if len(text) <= max_length:
        await ctx.send(text)
        return
    
    while text:
        chunk = text[:max_length]
        # Find last newline to avoid splitting mid-word
        last_newline = chunk.rfind('\n')
        if last_newline > 100:  # Ensure chunk isn't too short
            chunk = chunk[:last_newline]
        
        # Remove chunk from text
        text = text[len(chunk):].lstrip()
        
        if chunk.strip():  # Don't send empty messages
            await ctx.send(chunk)

@bot.command()
async def prompt(ctx, *, prompt: str):
    """Asks and returns ai answer"""
    print("Prompt asked:", prompt)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    generation_config = genai.types.GenerationConfig(
        temperature=0.7
    )
    
    response = model.generate_content(prompt, generation_config=generation_config)
    print(response)
    
    await split_and_send(ctx, response.text)

@bot.command()
async def roll(ctx, dice: str):
    """Rolls a dice in NdN format."""
    try:
        rolls, limit = map(int, dice.split('d'))
    except Exception:
        await ctx.send('Format has to be in NdN!')
        return

    result = ', '.join(str(random.randint(1, limit)) for r in range(rolls))
    await ctx.send(result)


@bot.command(description='For when you wanna settle the score some other way')
async def choose(ctx, *choices: str):
    """Chooses between multiple choices."""
    await ctx.send(random.choice(choices))


@bot.command()
async def repeat(ctx, times: int, content='repeating...'):
    """Repeats a message multiple times."""
    for i in range(times):
        await ctx.send(content)


@bot.command()
async def joined(ctx, member: discord.Member):
    """Says when a member joined."""
    # Joined at can be None in very bizarre cases so just handle that as well
    if member.joined_at is None:
        await ctx.send(f'{member} has no join date.')
    else:
        await ctx.send(f'{member} joined {discord.utils.format_dt(member.joined_at)}')


@bot.group()
async def cool(ctx):
    """Says if a user is cool.

    In reality this just checks if a subcommand is being invoked.
    """
    if ctx.invoked_subcommand is None:
        await ctx.send(f'No, {ctx.subcommand_passed} is not cool')


@cool.command(name='bot')
async def _bot(ctx):
    """Is the bot cool?"""
    await ctx.send('Yes, the bot is cool.')


bot.run(DISCORD_TOKEN)
