from typing import Any

import discord
from discord import app_commands

import json
import requests
from datetime import datetime, timedelta

import os
from dotenv import load_dotenv

load_dotenv()

class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        print("Slash commands synced!")

bot = MyBot()

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.tree.command(name="fetch", description="Fetched new data, can only be used by mangled :3")
async def fetch(interaction: discord.Interaction):
    if interaction.user.id != 897849927986712637:
        await interaction.response.send_message(
            "You aren't mangled OwO",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True) # chatgpt

    categorys = {
        1: "Vibro",
        2: "Tech",
        3: "Streams",
        5: "Jumps", # <3
        10: "Miscellaneous"
    }

    vibro = 0
    tech = 0
    streams = 0
    jumps = 0
    miscellaneous = 0
    
    base_url = "https://api-dev.guildsaber.com/"

    with open("users.json", "r") as f:
        users = json.load(f)

    NLCS_data: dict[str, Any] = {
        "Players": []
    } # chatgpt
    for id in users['users']:
        context_id = 1
        
        player_link = f"{base_url}players/{id}"
        cpp_link = f"{base_url}contexts/{context_id}/members/{id}/context-stats"
        ranked_link = f"{base_url}players/{id}/contexts/{context_id}/ranked-scores-with-ranked-map?rankedScoreTypes=Accepted&pageSize=2"
        
        player_response = requests.get(player_link)
        cpp_response = requests.get(cpp_link)
        ranked_response = requests.get(ranked_link)
        
        player_data = player_response.json()
        cpp_data = cpp_response.json()
        ranked_data = ranked_response.json()
        
        if ranked_data['data'] != [] and player_data != {} and cpp_data != {}:
            username = player_data['playerInfo']['username']
            total_cpp = round(cpp_data['simplePointsWithRank'][0]['points'], 1)
            rank = cpp_data['simplePointsWithRank'][0]['rank']
            highest_pass = ranked_data['data'][0]['rankedMap']['rating']['diffStar']

            for i, c in enumerate(cpp_data['simplePointsWithRank'], 0):
                if not "categoryId" in c:
                    continue

                try:
                    if c['pointId'] == 1 and c['categoryId']:
                        if c['categoryId'] == 1:
                            vibro = c['points']
                        if c['categoryId'] == 2:
                            tech = c['points']
                        if c['categoryId'] == 3:
                            streams = c['points']
                        if c['categoryId'] == 5:
                            jumps = c['points']
                        if c['categoryId'] == 10:
                            miscellaneous = c['points']
                except:
                    print(f"[ERROR] getting categoryId({i}) for id: {id}. api-link: {cpp_link}")
        else:
            print(f"unable to fetch for id: {id}")
            if ranked_data['data'] == []:
                print("reason: ranked_data == []")
            if player_data == {}:
                print("reason: player_data == {}")
            if cpp_data == {}:
                print("reason: cpp_data == {}")
            continue
        try:
            NLCS_data['Players'].append({
                "name": username,
                "cpp": total_cpp,
                "rank": rank,
                "lvl": highest_pass,
                "vibro": vibro,
                "tech": tech,
                "streams": streams,
                "jumps": jumps,
                "miscellaneous": miscellaneous
            })
        except:
            print(f"error adding {id}")
            
        print(f"Fetched for id {id}, {username}")
        # --- loop ends!!! ---
        
    NLCS_data['Players'] = sorted(
        NLCS_data['Players'],
        key=lambda player: player['cpp'],
        reverse=True
    ) # chatgpt
        
    with open("NLCS.json", 'w') as f:
        json.dump(NLCS_data, f, indent=4)

    bot_message = ""
    for id in users['users']:
        bot_message += (
            f"{id} "
        )
    await interaction.followup.send(f"Successfully fetched for ids: {bot_message}", ephemeral=True)
    

@bot.tree.command(name="register", description="Register your id to be added to the data")
@app_commands.describe(id="Enter your guildsaber ID, you can find it on dev.guildsaber.com")
async def register(interaction: discord.Interaction, id: int):
    mangled = await bot.fetch_user(897849927986712637)

    await mangled.send(
        f"**New register request**\n"
        f"User: **{interaction.user}** ({interaction.user.id})\n"
        f"Id: **{id}**"
    )

    await interaction.response.send_message(
        "Your request has been sent for verification",
        ephemeral=True
    )

@bot.tree.command(name="cpp", description="Display the cpp leadboard")
async def cpp(interaction: discord.Interaction):
    with open("NLCS.json", 'r') as f:
        data = json.load(f)
    
    desc = ""
    for i, p in enumerate(data['Players'], 1):
        name = p['name']
        points = p['cpp']
        lvl = p['lvl']
        
        desc += (
            f"**{i}. {name}**"
            f"{points} CPP | Lv.{lvl}\n\n"
        )
        
    embed=discord.Embed(
        title="CPP leaderboard",
        description=desc
    )
    
    await interaction.response.send_message(embed=embed)

bot.run(os.getenv('TOKEN')) # type: ignore