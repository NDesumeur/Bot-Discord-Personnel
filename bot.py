from bs4 import BeautifulSoup
from discord.ext import commands, tasks
import config
import asyncio
import datetime
from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pytz
import requests
import random
import discord
from discord.ext import commands
from ics import Calendar
import datetime
import os
import json
import webbrowser
import subprocess as sp
import platform
import shutil
import pathlib
import subprocess
intents = discord.Intents.default()
intents.message_content = True
intents.presences = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
from config import *




DAYS_FR = {
    "monday": "lundi",
    "tuesday": "mardi",
    "wednesday": "mercredi",
    "thursday": "jeudi",
    "friday": "vendredi",
    "saturday": "samedi",
    "sunday": "dimanche"
}



def load_json(file):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


@bot.group(name="code", invoke_without_command=True)
async def code(ctx):
    await ctx.send("Commandes disponibles : add, get, remove, list")

@code.command(name="add")
async def code_add(ctx, name: str, *, value: str):
    codes = load_json(CODES_FILE)
    codes[name] = value
    save_json(CODES_FILE, codes)
    await ctx.send(f"Code `{name}` ajouté.")

@code.command(name="get")
async def code_get(ctx, name: str):
    codes = load_json(CODES_FILE)
    value = codes.get(name)
    if value:
        await ctx.send(f"Code `{name}` : {value}")
    else:
        await ctx.send(f"Code `{name}` introuvable.")

@code.command(name="remove")
async def code_remove(ctx, name: str):
    codes = load_json(CODES_FILE)
    if name in codes:
        del codes[name]
        save_json(CODES_FILE, codes)
        await ctx.send(f"Code `{name}` supprimé.")
    else:
        await ctx.send(f"Code `{name}` introuvable.")

@code.command(name="list")
async def code_list(ctx):
    codes = load_json(CODES_FILE)
    if codes:
        msg = "\n".join(f"- {k}" for k in codes.keys())
        await ctx.send(f"Codes disponibles :\n{msg}")
    else:
        await ctx.send("Aucun code enregistré.")

@bot.group(name="todo", invoke_without_command=True)
async def todo(ctx):
    await ctx.send("Commandes disponibles : add, list, done, remove")

@todo.command(name="add")
async def todo_add(ctx, *, task: str):
    todos = load_json(TODO_FILE)
    task_id = str(len(todos) + 1)
    todos[task_id] = {"task": task, "done": False}
    save_json(TODO_FILE, todos)
    await ctx.send(f"Tâche ajoutée : `{task}` (ID {task_id})")

@todo.command(name="list")
async def todo_list(ctx):
    todos = load_json(TODO_FILE)
    if not todos:
        await ctx.send("Aucune tâche pour le moment.")
        return
    msg = ""
    for tid, t in todos.items():
        status = "✅" if t["done"] else "❌"
        msg += f"{tid}. [{status}] {t['task']}\n"
    await ctx.send(msg)

@todo.command(name="done")
async def todo_done(ctx, task_id: str):
    todos = load_json(TODO_FILE)
    if task_id in todos:
        todos[task_id]["done"] = True
        save_json(TODO_FILE, todos)
        await ctx.send(f"Tâche {task_id} marquée comme faite.")
    else:
        await ctx.send(f"Tâche {task_id} introuvable.")

@todo.command(name="remove")
async def todo_remove(ctx, task_id: str):
    todos = load_json(TODO_FILE)
    if task_id in todos:
        del todos[task_id]
        save_json(TODO_FILE, todos)
        await ctx.send(f"Tâche {task_id} supprimée.")
    else:
        await ctx.send(f"Tâche {task_id} introuvable.")

@bot.group(name="remind", invoke_without_command=True)
async def remind(ctx):
    await ctx.send("Commandes disponibles : me, list, remove")

@remind.command(name="me")
async def remind_me(ctx, time: str, *, message: str):
    unit = time[-1]
    amount = int(time[:-1])
    delay = 0
    if unit == "m":
        delay = amount * 60
    elif unit == "h":
        delay = amount * 3600
    else:
        await ctx.send("Format de temps invalide (ex: 10m ou 2h)")
        return

    reminders = load_json(REMINDERS_FILE)
    rid = str(len(reminders) + 1)
    remind_time = (datetime.datetime.now() + datetime.timedelta(seconds=delay)).isoformat()
    reminders[rid] = {"message": message, "time": remind_time}
    save_json(REMINDERS_FILE, reminders)

    await ctx.send(f"Rappel `{message}` ajouté pour dans {time} (ID {rid}).")

@remind.command(name="list")
async def remind_list(ctx):
    reminders = load_json(REMINDERS_FILE)
    if not reminders:
        await ctx.send("Aucun rappel.")
        return
    msg = ""
    for rid, r in reminders.items():
        msg += f"{rid}. {r['message']} à {r['time']}\n"
    await ctx.send(msg)

@remind.command(name="remove")
async def remind_remove(ctx, rid: str):
    reminders = load_json(REMINDERS_FILE)
    if rid in reminders:
        del reminders[rid]
        save_json(REMINDERS_FILE, reminders)
        await ctx.send(f"Rappel {rid} supprimé.")
    else:
        await ctx.send(f"Rappel {rid} introuvable.")

@tasks.loop(seconds=30)
async def check_reminders():
    await bot.wait_until_ready()
    reminders = load_json(REMINDERS_FILE)
    now = datetime.datetime.now()
    changed = False
    for rid, r in list(reminders.items()):
        remind_time = datetime.datetime.fromisoformat(r["time"])
        if now >= remind_time:
            channel = bot.get_channel(1423348661693448252)  
            if channel:
                await channel.send(f"Rappel : {r['message']}")
            del reminders[rid]
            changed = True
    if changed:
        save_json(REMINDERS_FILE, reminders)

def get_events_for_date(target_date):
    with open(ICAL_FILE, "r", encoding="utf-8") as f:
        calendar = Calendar(f.read())
    events = [e for e in calendar.events if e.begin.date() == target_date]
    return sorted(events, key=lambda e: e.begin)


def get_events_for_date_camille(target_date):
    """Idem que get_events_for_date mais pour le fichier ICS de Camille."""
    try:
        with open(CAMILLE_ICAL_FILE, "r", encoding="utf-8") as f:
            calendar = Calendar(f.read())
    except FileNotFoundError:
        return []
    events = [e for e in calendar.events if e.begin.date() == target_date]
    return sorted(events, key=lambda e: e.begin)

def create_embed_for_events(events, target_date):
    if not events:
        embed = discord.Embed(
            title=f"Emploi du temps du {target_date.strftime('%d/%m/%Y')}",
            description="Pas de cours ce jour.",
            color=discord.Color.blue()
        )
        return embed

    embed = discord.Embed(
        title=f"Emploi du temps du {target_date.strftime('%d/%m/%Y')}",
        color=discord.Color.blue()
    )

    for event in events:
        start = event.begin.to('local').format("HH:mm")
        end = event.end.to('local').format("HH:mm")
        embed.add_field(
            name=f"{start} - {end} | {event.name}",
            value=f"Lieu : {event.location if event.location else 'Non précisé'}",
            inline=False
        )
    return embed

@bot.command(name="edt")
async def edt(ctx, date_str: str = None):
    if date_str:
        try:
            target_date = datetime.datetime.strptime(date_str, "%d/%m/%Y").date()
        except ValueError:
            await ctx.send("Format de date invalide. Utilisez JJ/MM/AAAA.")
            return
    else:
        target_date = datetime.date.today()

    events = get_events_for_date(target_date)
    embed = create_embed_for_events(events, target_date)
    await ctx.send(embed=embed)


@bot.command(name="edt_camille")
async def edt_camille(ctx, date_str: str = None):
    """Affiche l'emploi du temps de Camille pour une date donnée ou aujourd'hui."""
    if date_str:
        try:
            target_date = datetime.datetime.strptime(date_str, "%d/%m/%Y").date()
        except ValueError:
            await ctx.send("Format de date invalide. Utilisez JJ/MM/AAAA.")
            return
    else:
        target_date = datetime.date.today()

    events = get_events_for_date_camille(target_date)
    embed = create_embed_for_events(events, target_date)
    await ctx.send(embed=embed)

@tasks.loop(seconds=10)
async def send_daily_edt():
    await bot.wait_until_ready()
    today_str = datetime.date.today().isoformat()
    last_date = load_json(LAST_EDT_DATE_FILE).get("date")
    
    if last_date != today_str:
        channel = bot.get_channel(EDT_CHANNEL_ID)
        if channel:
            today = datetime.date.today()
            events = get_events_for_date(today)
            embed = create_embed_for_events(events, today)
            await channel.send(embed=embed)
            
            save_json(LAST_EDT_DATE_FILE, {"date": today_str})


@tasks.loop(seconds=10)
async def send_daily_edt_camille():
    """Envoie quotidiennement l'EDT de Camille dans le channel configuré si pas déjà envoyé aujourd'hui."""
    await bot.wait_until_ready()
    today_str = datetime.date.today().isoformat()
    last_date = load_json(LAST_EDT_DATE_CAMILLE_FILE).get("date")

    if last_date != today_str:
        channel = bot.get_channel(CAMILLE_EDT_CHANNEL_ID)
        if channel:
            today = datetime.date.today()
            events = get_events_for_date_camille(today)
            embed = create_embed_for_events(events, today)
            await channel.send(embed=embed)
            save_json(LAST_EDT_DATE_CAMILLE_FILE, {"date": today_str})
@bot.command(name="prochain_cours")
async def prochain_cours(ctx):
    local_tz = pytz.timezone("Europe/Paris")  
    now = datetime.datetime.now(local_tz)  
    
    today = now.date()
    
    events_today = get_events_for_date(today)
    events_today = [e for e in events_today if e.begin.to('local').datetime > now]
    events_today.sort(key=lambda e: e.begin)
    
    if events_today:
        next_event = events_today[0]
        start = next_event.begin.to('local').format("HH:mm")
        end = next_event.end.to('local').format("HH:mm")
        embed = discord.Embed(
            title="Prochain cours",
            description=f"{next_event.name}\nLieu : {next_event.location or 'Non précisé'}",
            color=discord.Color.green()
        )
        embed.add_field(name="Horaire", value=f"{start} - {end}", inline=True)
        await ctx.send(embed=embed)
    else:
        tomorrow = today + datetime.timedelta(days=1)
        events_tomorrow = get_events_for_date(tomorrow)
        if events_tomorrow:
            next_event = events_tomorrow[0]
            start = next_event.begin.to('local').format("HH:mm")
            end = next_event.end.to('local').format("HH:mm")
            embed = discord.Embed(
                title="Prochain cours (demain)",
                description=f"{next_event.name}\nLieu : {next_event.location or 'Non précisé'}",
                color=discord.Color.green()
            )
            embed.add_field(name="Horaire", value=f"{start} - {end}", inline=True)
            await ctx.send(embed=embed)
        else:
            await ctx.send("Aucun cours prévu aujourd’hui ou demain.")



@bot.command(name="edt_semaine")
async def edt_semaine(ctx):
    local_tz = pytz.timezone("Europe/Paris")
    today = datetime.datetime.now(local_tz).date()
    monday = today - datetime.timedelta(days=today.weekday())  

    embed = discord.Embed(
        title="Emploi du temps de la semaine",
        description="Voici tous les cours prévus cette semaine",
        color=discord.Color.blue()
    )

    for i in range(7):  
        day_date = monday + datetime.timedelta(days=i)
        day_en = day_date.strftime("%A").lower()  
        day_fr = DAYS_FR.get(day_en, day_en)      

        events = get_events_for_date(day_date)
        if events:
            content = ""
            for e in sorted(events, key=lambda x: x.begin):
                start = e.begin.to('local').format("HH:mm")
                end = e.end.to('local').format("HH:mm")
                content += f"{start}-{end} | {e.name} ({e.location or 'Non précisé'})\n"
        else:
            content = "Pas de cours"

        embed.add_field(name=f"{day_fr} {day_date.strftime('%d/%m')}", value=content, inline=False)

    await ctx.send(embed=embed)


def get_lens_weather():
    try:
        url = (
            "https://api.open-meteo.com/v1/forecast?latitude=50.4319&longitude=2.8315"
            "&current_weather=true&hourly=precipitation&timezone=Europe%2FParis"
        )
        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            temp = data["current_weather"]["temperature"]
            code = data["current_weather"]["weathercode"]
            weather_map = {
                0: "Ensoleillé ",
                1: "Principalement clair ",
                2: "Partiellement nuageux ",
                3: "Couvert ",
                45: "Brouillard ",
                48: "Brouillard givrant ",
                51: "Bruine légère ",
                53: "Bruine modérée ",
                55: "Bruine dense ",
                56: "Bruine verglaçante légère ",
                57: "Bruine verglaçante dense ",
                61: "Pluie faible ",
                63: "Pluie modérée ",
                65: "Pluie forte ",
                66: "Pluie verglaçante légère ",
                67: "Pluie verglaçante forte ",
                71: "Chute de neige faible ",
                73: "Chute de neige modérée ",
                75: "Chute de neige forte ",
                77: "Grésil ",
                80: "Averses faibles ",
                81: "Averses modérées ",
                82: "Averses fortes ",
                85: "Averses de neige faibles ",
                86: "Averses de neige fortes ",
                95: "Orage ",
                96: "Orage avec grêle faible ",
                99: "Orage avec grêle forte "
            }
            description = weather_map.get(code, "(inconnu)")
            precip = data.get("hourly", {}).get("precipitation", [])
            hours = data.get("hourly", {}).get("time", [])
            today = datetime.datetime.now().date().isoformat()
            pluie = False
            for h, p in zip(hours, precip):
                if h.startswith(today) and p >= 0.1:
                    pluie = True
                    break
            rain_forecast = " Il va probablement pleuvoir aujourd'hui." if pluie else "Pas de pluie prévue aujourd'hui."
            return temp, description, rain_forecast
        return None, None, None
    except Exception:
        return None, None

@bot.command(name="meteo")
async def meteo(ctx):
    temp, desc, rain = get_lens_weather()
    if temp is not None:
        embed = discord.Embed(
            title=" Météo à Lens",
            description=desc,
            color=discord.Color.blue()
        )
        embed.add_field(name=" Température", value=f"{temp}°C", inline=True)
        embed.add_field(name=" Prévision", value=rain, inline=False)
        await ctx.send(embed=embed)
    else:
        await ctx.send("Impossible de récupérer la météo à Lens.")


@bot.command(name="affluence")
async def affluence(ctx):
    """Affiche l'affluence actuelle de la BU en utilisant l'API configurée dans config.AFFLUENCE_API_URL."""
    # Config depuis config.py
    try:
        api_url = AFFLUENCE_API_URL
        place_name = AFFLUENCE_PLACE_NAME
    except NameError:
        await ctx.send("La configuration d'affluence est absente. Mettez `AFFLUENCE_API_URL` dans `config.py`.")
        return

    if not api_url:
        await ctx.send("L'API d'affluence n'est pas configurée. Mettez `AFFLUENCE_API_URL` dans `config.py`.")
        return

    try:
        resp = requests.get(api_url, timeout=6)
    except Exception as e:
        await ctx.send(f"Erreur lors de la requête d'affluence : {e}")
        return

    if resp.status_code != 200:
        await ctx.send(f"API d'affluence a renvoyé le statut HTTP {resp.status_code}.")
        return

    # Essayer JSON d'abord
    data = None
    try:
        data = resp.json()
    except Exception:
        data = None

    # Si pas de JSON, tenter de parser la page Affluences (HTML)
    if data is None:
        try:
            soup = BeautifulSoup(resp.text, "html.parser")
            # Affluences affiche un pourcentage comme '20% d\'occupation' — on cherche un texte contenant '%'
            text = soup.get_text(separator=" \n ")
            # Chercher le premier motif 'NN%'
            import re
            m = re.search(r"(\d{1,3})\s?%", text)
            if m:
                number = int(m.group(1))

                # essayer d'extraire la capacité (nombre de places assises)
                capacity = None
                # Cherche les mentions explicites autour de 'places assises' ou 'Nombre de places'
                try:
                    # pattern like 'Nombre de places assises : 125' ou 'Nombre de places assises :125'
                    cm = re.search(r"Nombre\s+de\s+places\s+assises\s*[:\u00A0]?\s*(\d{1,5})", text, re.IGNORECASE)
                    if not cm:
                        # fallback: 'places assises : 125' ou '125 places assises'
                        cm = re.search(r"places\s+assises\s*[:\u00A0]?\s*(\d{1,5})", text, re.IGNORECASE)
                    if not cm:
                        cm = re.search(r"(\d{1,5})\s+places\s+assises", text, re.IGNORECASE)
                    if cm:
                        capacity = int(cm.group(1))
                except Exception:
                    capacity = None

                # construire embed avec estimation
                if number < 20:
                    status = "Faible"
                    color = discord.Color.green()
                elif number < 60:
                    status = "Moyenne"
                    color = discord.Color.gold()
                else:
                    status = "Élevée"
                    color = discord.Color.red()

                embed = discord.Embed(title=f"Affluence — {place_name}", color=color)
                embed.add_field(name="Taux d'occupation", value=f"{number}%", inline=True)
                embed.add_field(name="Niveau", value=status, inline=True)

                if capacity:
                    approx = int(round(capacity * number / 100.0))
                    embed.add_field(name="Estimation personnes", value=f"~{approx} / {capacity} places", inline=False)
                await ctx.send(embed=embed)
                return
        except Exception as e:
            await ctx.send(f"Impossible d'analyser la page d'affluence : {e}")
            return

        await ctx.send("Impossible d'extraire d'informations d'affluence depuis la page fournie.")
        return

    # Cherche des clés communes
    candidates = ["count", "affluence", "occupancy", "people", "value"]
    value = None
    if isinstance(data, dict):
        for k in candidates:
            if k in data:
                value = data[k]
                break

    # Si la réponse est un nombre directement
    if value is None:
        if isinstance(data, (int, float)):
            value = data
        elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], (int, float)):
            value = data[0]

    if value is None:
        await ctx.send("Impossible d'extraire un nombre d'affluence depuis la réponse de l'API.")
        return

    try:
        number = int(value)
    except Exception:
        try:
            number = int(float(value))
        except Exception:
            await ctx.send("La valeur d'affluence reçue n'est pas numérique.")
            return

    # Déterminer le statut (seuils simples)
    if number < 20:
        status = "Faible"
        color = discord.Color.green()
    elif number < 60:
        status = "Moyenne"
        color = discord.Color.gold()
    else:
        status = "Élevée"
        color = discord.Color.red()

    embed = discord.Embed(title=f"Affluence — {place_name}", color=color)
    embed.add_field(name="Présents", value=f"{number}", inline=True)
    embed.add_field(name="Niveau", value=status, inline=True)


    await ctx.send(embed=embed)


@tasks.loop(minutes=10)
async def send_daily_temperature():
    await bot.wait_until_ready()
    today_str = datetime.date.today().isoformat()
    last_dates = load_json(LAST_TEMP_DATE_FILE)
    
    if last_dates.get("temperature") != today_str:
        channel = bot.get_channel(TEMPERATURE_CHANNEL_ID)
        if channel:
            temp, desc, rain = get_lens_weather()
            if temp is not None:
                embed = discord.Embed(
                    title=" Météo du jour à Lens",
                    description=desc,
                    color=discord.Color.blue()
                )
                embed.add_field(name=" Température", value=f"{temp}°C", inline=True)
                embed.add_field(name=" Prévision", value=rain, inline=False)
                await channel.send(embed=embed)
            else:
                await channel.send("Impossible de récupérer la météo à Lens.")
            
            last_dates["temperature"] = today_str
            save_json(LAST_TEMP_DATE_FILE, last_dates)

@bot.command(name="clear")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 100):
    """Supprime un nombre de messages dans le channel courant (par défaut 100)."""
    deleted = await ctx.channel.purge(limit=amount)
    await ctx.send(f"{len(deleted)} messages supprimés.", delete_after=1)

@bot.command(name="coin")
async def coin(ctx):
    result = random.choice(["Pile", "Face"])
    await ctx.send(f"{result} !")


@bot.command(name="randomanime")
async def randomanime(ctx):
    if ctx.channel.id != RANDOM_ANIME_CHANNEL_ID:
        await ctx.send("Cette commande ne peut être utilisée que dans le channel random anime.")
        return
    try:
        max_id = 60000  
        for _ in range(20):  
            random_id = random.randint(1, max_id)
            url = f"https://api.jikan.moe/v4/anime/{random_id}"
            resp = requests.get(url)
            if resp.status_code == 200:
                data = resp.json().get("data")
                if data:
                    synopsis = data.get("synopsis")
                    rank = data.get("rank")
                    if synopsis and synopsis.strip() and rank:
                        title = data.get("title", "Inconnu")
                        image_url = data.get("images", {}).get("jpg", {}).get("large_image_url")
                        anime_url = data.get("url", "https://myanimelist.net/anime/")
                        episodes = data.get("episodes", "?")
                        status = data.get("status", "?")
                        start_date = data.get("aired", {}).get("from", "?")

                        embed = discord.Embed(
                            title=title,
                            url=anime_url,
                            description=f"**Synopsis :**\n{synopsis[:500]}{'...' if len(synopsis) > 500 else ''}",
                            color=discord.Color.purple() 
                        )
                        embed.set_thumbnail(url=image_url)  
                        embed.add_field(name="Rank", value=rank, inline=True)
                        embed.add_field(name="Épisodes", value=episodes, inline=True)
                        embed.add_field(name="Statut", value=status, inline=True)
                        embed.add_field(name="Début", value=start_date[:10] if start_date else "?", inline=True)


                        await ctx.send(embed=embed)
                        return
        await ctx.send("Impossible de trouver un anime aléatoire avec description et rank après plusieurs essais.")
    except Exception as e:
        await ctx.send(f"Erreur lors de la récupération : {e}")

@tasks.loop(minutes=10)
async def send_daily_planning_task():
    await bot.wait_until_ready()
    today_str = datetime.date.today().isoformat()
    last_date = load_json(LAST_PLANNING_DATE_FILE).get("date")

    if last_date != today_str:
        channel = bot.get_channel(config.PLANNING_CHANNEL_ID)
        if channel:
            planning_data = get_vo_planning()
            if planning_data:
                day_en = datetime.datetime.now().strftime("%A").lower()
                day_fr = DAYS_FR.get(day_en, day_en.capitalize())

                animes = planning_data.get(day_fr.capitalize(), [])
                if animes:
                    content = "\n".join(f"• {a}" for a in animes)
                else:
                    content = "Aucun anime prévu aujourd’hui."

                embed = discord.Embed(
                    title=f"Planning du {day_fr.capitalize()} (Anime-Sama)",
                    description="Voici les sorties VO / VOSTFR du jour :",
                    color=discord.Color.purple()
                )
                embed.add_field(name=day_fr.capitalize(), value=content, inline=False)

                await channel.send(embed=embed)
                print(f"Planning du jour envoyé ({day_fr}).")
            else:
                await channel.send("Impossible de récupérer le planning Anime-Sama aujourd’hui.")
                print("Échec récupération planning.")

            save_json(LAST_PLANNING_DATE_FILE, {"date": today_str})


def get_citation_du_jour():
    """
    Récupère une citation du jour depuis l'API ZenQuotes.

    Utilise https://zenquotes.io/api/today qui renvoie normalement un tableau JSON
    contenant un objet avec les clés 'q' (quote) et 'a' (author).
    Cette fonction est robuste : elle gère les réponses au format liste ou dictionnaire,
    tente un endpoint alternatif (/random) en fallback, et ignore les réponses HTML.
    """
    try:
        url = "https://zenquotes.io/api/today"
        headers = {"Accept": "application/json"}
        resp = requests.get(url, headers=headers, timeout=10)

        # Si la réponse n'est pas JSON (ex: page de documentation HTML), on tente un fallback
        data = None
        if resp.status_code == 200:
            try:
                data = resp.json()
            except ValueError:
                data = None

        # fallback vers /api/random si nécessaire
        if not data:
            try:
                resp2 = requests.get("https://zenquotes.io/api/random", headers=headers, timeout=10)
                if resp2.status_code == 200:
                    try:
                        data = resp2.json()
                    except ValueError:
                        data = None
            except Exception:
                data = None

        if not data:
            return None

        # data peut être une liste ou un dict
        item = None
        if isinstance(data, list) and len(data) > 0:
            item = data[0]
        elif isinstance(data, dict):
            item = data

        if not item:
            return None

        # clés attendues selon l'API : q (quote) et a (author)
        quote = item.get("q") or item.get("quote") or item.get("content")
        author = item.get("a") or item.get("author")

        if not quote or not author:
            return None

        # Traduction en français (LibreTranslate puis MyMemory en fallback)
        quote_fr = quote
        try:
            lt_url = "https://libretranslate.de/translate"
            lt_headers = {"Content-Type": "application/json", "Accept": "application/json"}
            payload = {"q": quote, "source": "auto", "target": "fr", "format": "text"}
            tr = requests.post(lt_url, json=payload, headers=lt_headers, timeout=8)
            if tr.status_code == 200:
                try:
                    tr_json = tr.json()
                    translated = tr_json.get("translatedText") or tr_json.get("translated")
                    if translated:
                        quote_fr = translated
                except ValueError:
                    pass
        except Exception:
            pass

        # Fallback : MyMemory API
        if quote_fr == quote:
            try:
                params = {"q": quote, "langpair": "en|fr"}
                mm = requests.get("https://api.mymemory.translated.net/get", params=params, timeout=8)
                if mm.status_code == 200:
                    try:
                        mmj = mm.json()
                        translated = mmj.get("responseData", {}).get("translatedText")
                        if translated:
                            quote_fr = translated
                    except ValueError:
                        pass
            except Exception:
                pass

        # Retourne le texte et l'auteur séparément pour faciliter l'affichage en embed
        return quote_fr, author
    except Exception as e:
        print("Erreur récupération citation :", e)
        return None
    except Exception:
        return None

@tasks.loop(minutes=10)
async def daily_citation_task():
    await bot.wait_until_ready()
    
    today_str = datetime.date.today().isoformat()
    last_dates = load_json(LAST_CITATION_FILE)

    if last_dates.get("citation") != today_str:
        channel = bot.get_channel(CITATION_CHANNEL_ID)
        if channel:
            # get_citation_du_jour is blocking (requests). Run in thread to avoid blocking the event loop.
            res = await asyncio.to_thread(get_citation_du_jour)
            if res:
                quote_text, author = res
                embed = discord.Embed(
                    description=f"{quote_text}",
                    color=discord.Color.blue()
                )
                embed.set_footer(text=f"— {author}")
                await channel.send(embed=embed)
                last_dates["citation"] = today_str
                save_json(LAST_CITATION_FILE, last_dates)
            else:
                print("Impossible de récupérer la citation du jour.")


@bot.command(name="quote")
async def quote_command(ctx, lang: str = "fr"):
    """Commande manuelle pour obtenir une citation. Lang peut être 'fr' ou 'en'."""
    # run the blocking quote fetch in a thread
    res = await asyncio.to_thread(get_citation_du_jour)
    if not res:
        await ctx.send("Impossible de récupérer la citation pour le moment.")
        return

    quote_text, author = res

    # Si l'utilisateur demande l'anglais, on ne traduit pas (get_citation_du_jour renvoie déjà en FR)
    if lang.lower() == "en":
        # refetch raw english quote from zenquotes
        def fetch_raw():
            try:
                resp = requests.get("https://zenquotes.io/api/random", timeout=8)
                raw = None
                if resp.status_code == 200:
                    try:
                        j = resp.json()
                        if isinstance(j, list) and len(j) > 0:
                            return j[0]
                        elif isinstance(j, dict):
                            return j
                    except Exception:
                        return None
            except Exception:
                return None
            return None

        raw = await asyncio.to_thread(fetch_raw)
        if raw:
            q_en = raw.get("q") or raw.get("quote") or raw.get("content")
            a_en = raw.get("a") or raw.get("author")
            embed = discord.Embed(description=q_en or quote_text, color=discord.Color.blue())
            embed.set_footer(text=f"— {a_en or author}")
            await ctx.send(embed=embed)
            return

    embed = discord.Embed(description=quote_text, color=discord.Color.blue())
    embed.set_footer(text=f"— {author}")
    await ctx.send(embed=embed)



def get_citation_du_jour():
    """
    Récupère une citation du jour depuis l'API ZenQuotes.

    Utilise https://zenquotes.io/api/today qui renvoie normalement un tableau JSON
    contenant un objet avec les clés 'q' (quote) et 'a' (author).
    Cette fonction est robuste : elle gère les réponses au format liste ou dictionnaire,
    tente un endpoint alternatif (/random) en fallback, et ignore les réponses HTML.
    """
    try:
        url = "https://zenquotes.io/api/today"
        headers = {"Accept": "application/json"}
        resp = requests.get(url, headers=headers, timeout=10)

        # Si la réponse n'est pas JSON (ex: page de documentation HTML), on tente un fallback
        data = None
        if resp.status_code == 200:
            try:
                data = resp.json()
            except ValueError:
                data = None

        # fallback vers /api/random si nécessaire
        if not data:
            try:
                resp2 = requests.get("https://zenquotes.io/api/random", headers=headers, timeout=10)
                if resp2.status_code == 200:
                    try:
                        data = resp2.json()
                    except ValueError:
                        data = None
            except Exception:
                data = None

        if not data:
            return None

        # data peut être une liste ou un dict
        item = None
        if isinstance(data, list) and len(data) > 0:
            item = data[0]
        elif isinstance(data, dict):
            item = data

        if not item:
            return None

        # clés attendues selon l'API : q (quote) et a (author)
        quote = item.get("q") or item.get("quote") or item.get("content")
        author = item.get("a") or item.get("author")

        if not quote or not author:
            return None

        # Traduction en français (LibreTranslate puis MyMemory en fallback)
        quote_fr = quote
        try:
            lt_url = "https://libretranslate.de/translate"
            lt_headers = {"Content-Type": "application/json", "Accept": "application/json"}
            payload = {"q": quote, "source": "auto", "target": "fr", "format": "text"}
            tr = requests.post(lt_url, json=payload, headers=lt_headers, timeout=8)
            if tr.status_code == 200:
                try:
                    tr_json = tr.json()
                    translated = tr_json.get("translatedText") or tr_json.get("translated")
                    if translated:
                        quote_fr = translated
                except ValueError:
                    pass
        except Exception:
            pass

        # Fallback : MyMemory API
        if quote_fr == quote:
            try:
                params = {"q": quote, "langpair": "en|fr"}
                mm = requests.get("https://api.mymemory.translated.net/get", params=params, timeout=8)
                if mm.status_code == 200:
                    try:
                        mmj = mm.json()
                        translated = mmj.get("responseData", {}).get("translatedText")
                        if translated:
                            quote_fr = translated
                    except ValueError:
                        pass
            except Exception:
                pass

        # Retourne le texte et l'auteur séparément pour faciliter l'affichage en embed
        return quote_fr, author
    except Exception as e:
        print("Erreur récupération citation :", e)
        return None
    except Exception:
        return None

@tasks.loop(minutes=10)
async def daily_citation_task():
    await bot.wait_until_ready()
    
    today_str = datetime.date.today().isoformat()
    last_dates = load_json(LAST_CITATION_FILE)

    if last_dates.get("citation") != today_str:
        channel = bot.get_channel(CITATION_CHANNEL_ID)
        if channel:
            # get_citation_du_jour is blocking (requests). Run in thread to avoid blocking the event loop.
            res = await asyncio.to_thread(get_citation_du_jour)
            if res:
                quote_text, author = res
                embed = discord.Embed(
                    description=f"{quote_text}",
                    color=discord.Color.blue()
                )
                embed.set_footer(text=f"— {author}")
                await channel.send(embed=embed)
                last_dates["citation"] = today_str
                save_json(LAST_CITATION_FILE, last_dates)
            else:
                print("Impossible de récupérer la citation du jour.")


def get_fact_du_jour():
    try:
        resp = requests.get("https://uselessfacts.jsph.pl/random.json?language=en", timeout=8)
        fact = None
        if resp.status_code == 200:
            j = resp.json()
            fact = j.get("text")
            print("Fait récupéré depuis l'API en anglais.")

        if not fact:
            return None

        # --- Traduction en français (LibreTranslate puis MyMemory) ---
        fact_fr = fact
        try:
            # LibreTranslate
            tr = requests.post(
                "https://libretranslate.de/translate",
                json={"q": fact, "source": "en", "target": "fr", "format": "text"},
                headers={"Content-Type": "application/json"}, timeout=8
            )
            if tr.status_code == 200:
                fact_fr = tr.json().get("translatedText") or fact
        except Exception:
            pass

        if fact_fr == fact:
            try:
                # MyMemory fallback
                params = {"q": fact, "langpair": "en|fr"}
                mm = requests.get("https://api.mymemory.translated.net/get", params=params, timeout=8)
                if mm.status_code == 200:
                    fact_fr = mm.json().get("responseData", {}).get("translatedText") or fact
            except Exception:
                pass

        return fact_fr
    except Exception as e:
        print("Erreur récupération du fait :", e)
        return None

# --- Tâche automatique ---
@tasks.loop(minutes=10)
async def daily_fact_task():
    await bot.wait_until_ready()
    today_str = datetime.date.today().isoformat()
    last_dates = load_json(LAST_FACT_FILE)

    if last_dates.get("fact") != today_str:
        channel = bot.get_channel(FACT_CHANNEL_ID)
        if channel:
            fact = await asyncio.to_thread(get_fact_du_jour)
            if fact:
                embed = discord.Embed(
                    title="💡 Fait du jour",
                    description=fact,
                    color=discord.Color.purple()
                )
                await channel.send(embed=embed)
                last_dates["fact"] = today_str
                save_json(LAST_FACT_FILE, last_dates)

# --- Commande manuelle ---
@bot.command(name="fact")
async def fact_command(ctx):
    """Envoie un fait aléatoire en français."""
    fact = await asyncio.to_thread(get_fact_du_jour)
    if fact:
        embed = discord.Embed(
            title="💡 Fait aléatoire",
            description=fact,
            color=discord.Color.purple()
        )
        await ctx.send(embed=embed)
    else:
        await ctx.send("Impossible de récupérer un fait pour le moment.")

@bot.command(name="helpme")
async def helpme(ctx):
    commands_list = [
        " **Codes**",
        "`!code add <nom> <valeur>` : Ajouter un code",
        "`!code get <nom>` : Récupérer un code",
        "`!code remove <nom>` : Supprimer un code",
        "`!code list` : Lister tous les codes",
        "",
        " **To-Do List**",
        "`!todo add <tâche>` : Ajouter une tâche",
        "`!todo list` : Lister les tâches",
        "`!todo done <id>` : Marquer une tâche comme faite",
        "`!todo remove <id>` : Supprimer une tâche",
        "",
        " **Rappels**",
        "`!remind me <temps> <message>` : Ajouter un rappel (ex: 10m, 2h)",
        "`!remind list` : Lister les rappels",
        "`!remind remove <id>` : Supprimer un rappel",
        "",
        " **Musique**",
        "`!play_music` : jouer une musique aléatoire parmis les musiques ajoutées",
        "`!add_music <id> <url_youtube>` : Ajouter une musique depuis une URL YouTube",
        "`!add_music_ado <id> <url_youtube>` : Ajouter une musique d'Ado depuis une URL YouTube",
        "`!play_music_ado` : jouer une musique aléatoire parmis les musiques d'Ado ajoutées",
        "",
        " **Fac**",
        "`!edt` : Afficher l'emploi du temps d'aujourd'hui",
        "`!edt <JJ/MM/AAAA>` : Emploi du temps pour une date précise",
        "`!edt_semaine` : Afficher l'emploi du temps complet de la semaine",
        "`!prochain_cours` : Afficher le prochain cours",
        "`!moodle` : Ouvre le site Moodle de l'Université d'Artois",
        "`!zimbra` : Ouvre le webmail Zimbra de l'Université d'Artois",
        "`!vscode` : Ouvre Visual Studio Code dans le projet local",
        "`!prochain_stage` : Affiche la prochaine présentation d'entreprise",
        "`!affluence` : Afficher l'affluence actuelle de la BU",
        "",
        " **Météo**",
        "`!meteo` : Afficher la météo à Lens",
        "",
        " **Menu RU**",
        "`!menu` : Afficher le menu du jour",
        "`!menu <jour>` : Afficher le menu pour un jour précis",
        "",
        " **Anime**",
        "`!randomanime` : Afficher un anime aléatoire",
        "`!planning` : Afficher le planning hebdomadaire des animes",
        "`!animesama` : Ouvre le site Anime-Sama",
        "`!animesama <nom_anime>` : Ouvre la page d’un anime spécifique sur Anime-Sama",
        "",
        " **Applications / Sites**",
        "`!riot` : Lance le client Riot Games",
        "`!steam` : Lance Steam",
        "`!youtube` : Ouvre YouTube",
        "`!twitch` : Ouvre Twitch",
        "`!open_page` : Ouvre une page vierge",
        "`!mon_site` : Ouvre mon site personnel",
        "`!github` : Ouvre GitHub",
        "",
        " ** Fun **",
        "`!quote [fr|en]` : Afficher une citation du jour (par défaut en français)",
        "`!fact` : Afficher un fait aléatoire",
        " **Autres**",
        "`!edt_camille` : Afficher l'emploi du temps de Camille",
        "`!edt_camille <JJ/MM/AAAA>` : Emploi du temps de Camille pour une date précise",
        "`!coin` : Lancer une pièce",
        "`!ping` : Vérifier si le bot répond",
        "`!clear <nombre>` : Supprimer des messages",
        "`!disconnect` : Déconnecter le bot",
        "`!helpme` : Afficher cette liste de commandes",
    ]

    embed = discord.Embed(
        title="Liste des commandes disponibles",
        description="\n".join(commands_list),
        color=discord.Color.purple()
    )

    await ctx.send(embed=embed)



@bot.command(name="disconnect")
@commands.is_owner()
async def disconnect(ctx):
    await ctx.send("Déconnexion du bot...")
    await bot.close()

def get_vo_planning():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)

    url = "https://anime-sama.fr/planning"
    driver.get(url)

    try:
        days = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
        planning = {}

        for i, day in enumerate(days):
            day_div = driver.find_element(By.ID, str((i+1) % 7))
            scripts = day_div.find_elements(By.TAG_NAME, "script")
            vo_animes = []

            for script in scripts:
                lines = script.get_attribute("innerHTML").splitlines()
                for line in lines:
                    if "cartePlanningAnime" in line and "VOSTFR" in line:
                        parts = line.strip().split('"')
                        try:
                            nom = parts[1]
                            heure = parts[7]
                            vo_animes.append(f"{heure} - {nom}" if heure != "?" else f"?? - {nom}")
                        except IndexError:
                            continue

            if vo_animes:
                planning[day] = vo_animes
            else:
                planning[day] = []

        return planning
    finally:
        driver.quit()



@bot.event
async def on_ready():
    print(f"Bot connecté en tant que {bot.user}")

    if not send_weekly_planning.is_running():
        send_weekly_planning.start()
        print("OK")

    if not send_daily_temperature.is_running():
        send_daily_temperature.start()
        print("OK")

    if not send_daily_edt.is_running():
        send_daily_edt.start()
        print("OK")
    
        if not send_daily_edt_camille.is_running():
            send_daily_edt_camille.start()
            print("OK")

    if not send_menu_daily_task.is_running():
        send_menu_daily_task.start()
        print("OK")

    if not check_reminders.is_running():
        check_reminders.start()
        print("OK")

    if not send_daily_planning_task.is_running():
        send_daily_planning_task.start()
        print("OK")

    if not daily_citation_task.is_running():
        daily_citation_task.start()
        print("OK")

    if not daily_fact_task.is_running():
        daily_fact_task.start()
        print("OK")
    



@bot.command()
async def ping(ctx):
    await ctx.send("JE SUIS LÀ !")


@bot.command(name="planning")
async def planning(ctx):
    channel = bot.get_channel(config.PLANNING_CHANNEL_ID)
    if not channel:
        await ctx.send("Channel planning introuvable.")
        return

    planning_data = get_vo_planning()
    if not planning_data:
        await ctx.send("Impossible de récupérer le planning pour le moment.")
        return

    embed = discord.Embed(
        title="Planning hebdomadaire des animes",
        description="Planning VO / VOSTFR de la semaine depuis Anime-Sama.",
        color=discord.Color.purple()
    )

    for day, animes in planning_data.items():
        if animes:
            content = "\n".join(f"• {a}" for a in animes)
        else:
            content = "Aucun anime prévu"
        embed.add_field(name=day, value=content, inline=False)

    await channel.send(embed=embed)
    await ctx.send(f"Planning envoyé dans {channel.mention}")



@tasks.loop(hours=24)
async def send_weekly_planning():
    now = datetime.datetime.now()
    if now.weekday() == 0 and now.hour == 10:  
        channel = bot.get_channel(config.PLANNING_CHANNEL_ID)
        if not channel:
            print("Channel planning introuvable.")
            return

        planning_data = get_vo_planning()
        if not planning_data:
            print("Impossible de générer le planning.")
            return

        embed = discord.Embed(
            title="Planning hebdomadaire des animes",
            description="Planning VO / VOSTFR de la semaine depuis Anime-Sama.",
            color=discord.Color.purple()
        )

        for day, animes in planning_data.items():
            if animes:
                content = "\n".join(f"• {a}" for a in animes)
            else:
                content = "Aucun anime prévu"
            embed.add_field(name=day, value=content, inline=False)

        await channel.send(embed=embed)
        print("Planning hebdo envoyé.")


def get_menu_for_day(day: str):
    url = "https://www.crous-lille.fr/restaurant/r-u-de-lens"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            print("Erreur HTTP menu :", resp.status_code)
            return None
        html = resp.text
    except Exception as e:
        print("Erreur requête menu :", e)
        return None

    soup = BeautifulSoup(html, "html.parser")
    section_menus = soup.find("section", class_="menus")
    if not section_menus:
        print("Pas de <section class='menus'>")
        return None

    menus_div = section_menus.find_all("div", class_="menu")
    day_norm = day.strip().lower()
    for menu_div in menus_div:
        time_elem = menu_div.find("time", class_="menu_date_title")
        if not time_elem:
            continue
        date_text = time_elem.get_text().strip().lower()
        if day_norm in date_text:
            meal_divs = menu_div.find_all("div", class_="meal")
            for m in meal_divs:
                title = m.find("div", class_="meal_title")
                if title and title.get_text().strip().lower() in ["déjeuner", "midi"]:
                    menu_sections = {}
                    foodies = m.find("ul", class_="meal_foodies")
                    if not foodies:
                        continue
                    for li in foodies.find_all("li", recursive=False):
                        section_name = None
                        items = []
                        sub_ul = li.find("ul")
                        texts = li.find(text=True, recursive=False)
                        if texts:
                            section_name = texts.strip().capitalize()

                        if sub_ul:
                            for sub_li in sub_ul.find_all("li"):
                                txt = sub_li.get_text().strip().capitalize()
                                if txt:
                                    items.append(txt)
                        if section_name and items:
                            menu_sections[section_name] = items
                    return menu_sections
    return None


def _load_catalog():
    if os.path.exists(CATALOG_FILE):
        with open(CATALOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def _save_catalog(catalog):
    os.makedirs(os.path.dirname(CATALOG_FILE), exist_ok=True)
    with open(CATALOG_FILE, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)

def _yt_dlp_cmd():
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    import sys
    return [sys.executable, "-m", "yt_dlp"]

def _ensure_music_dir():
    os.makedirs(MUSIC_DIR, exist_ok=True)

def _get_duration(path):
    try:
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", path
        ]
        proc = sp.run(cmd, capture_output=True, text=True)
        return float(proc.stdout.strip())
    except Exception:
        return None

def _format_time(s):
    if not s:
        return "??:??"
    s = int(s)
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"

@bot.command()
async def add_music(ctx, music_id: str, *, url: str):
    """Télécharge une musique YouTube"""
    _ensure_music_dir()
    catalog = _load_catalog()

    if music_id in catalog:
        await ctx.send(f"⚠️ L'ID `{music_id}` existe déjà.")
        return

    embed = discord.Embed(
        title=f"⬇️ Téléchargement de '{music_id}'",
        description=f"[Lien source]({url})",
        color=discord.Color.orange()
    )
    embed.set_footer(text="Préparation du téléchargement…")
    msg = await ctx.send(embed=embed)

    out_tpl = os.path.join(MUSIC_DIR, f"{music_id}.%(ext)s")
    prefix = _yt_dlp_cmd()

    # --- Métadonnées
    info_cmd = prefix + ["--dump-json", "--no-playlist", url]
    info = None
    try:
        proc = sp.run(info_cmd, capture_output=True, text=True, timeout=15)
        if proc.returncode == 0:
            info = json.loads(proc.stdout)
    except Exception:
        pass

    title = info.get("title") if info else music_id
    thumb = info.get("thumbnail") if info else None

    embed.title = f"🎵 {title}"
    if thumb:
        embed.set_thumbnail(url=thumb)
    embed.set_footer(text="Téléchargement en cours…")
    await msg.edit(embed=embed)

    # --- Téléchargement audio
    cmd = prefix + [
        "--no-playlist",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", out_tpl, url
    ]
    proc = sp.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        embed.color = discord.Color.red()
        embed.set_footer(text="❌ Erreur pendant le téléchargement.")
        await msg.edit(embed=embed)
        return

    # --- Sauvegarde
    files = list(pathlib.Path(MUSIC_DIR).glob(f"{music_id}.*"))
    if not files:
        embed.color = discord.Color.red()
        embed.set_footer(text="❌ Fichier non trouvé.")
        await msg.edit(embed=embed)
        return

    catalog[music_id] = {
        "path": str(files[0]),
        "source": url,
        "title": title,
        "thumbnail": thumb
    }
    _save_catalog(catalog)

    embed.color = discord.Color.green()
    embed.set_footer(text="✅ Téléchargement terminé")
    await msg.edit(embed=embed)

class PlayerView(discord.ui.View):
    def __init__(self, ctx, vc):
        super().__init__(timeout=None)
        self.ctx = ctx
        self.vc = vc
        self.embed_msg = None
        self.embed = None
        self.current_id = None
        self.next_id = None
        self.start_time = None
        self.duration = None
        self.paused = False
        self.elapsed_paused = 0  # Temps total passé en pause

    async def start_song(self, music_id=None):
        catalog = _load_catalog()
        if not catalog:
            await self.ctx.send("❌ Aucune musique disponible.")
            return

        if not music_id:
            music_id = random.choice(list(catalog.keys()))
        self.current_id = music_id

        # Prochaine musique
        remaining = [m for m in catalog.keys() if m != music_id]
        self.next_id = random.choice(remaining) if remaining else None

        meta = catalog[music_id]
        fp = meta["path"]
        title = meta.get("title", music_id)
        url = meta.get("source", "")
        thumb = meta.get("thumbnail")
        self.duration = _get_duration(fp)
        self.start_time = time.time()
        self.elapsed_paused = 0
        self.paused = False

        if not self.vc.is_connected():
            await self.ctx.author.voice.channel.connect()

        # --- Jouer la musique
        src = discord.FFmpegPCMAudio(fp)
        def after_playing(error):
            asyncio.run_coroutine_threadsafe(self.next_song_safe(), bot.loop)

        self.vc.play(src, after=after_playing)

        # --- Embed
        self.embed = discord.Embed(
            title=f"🎧 {title}",
            description=f"[Ouvrir sur YouTube]({url})",
            color=discord.Color.from_rgb(30, 215, 96)
        )
        if thumb:
            self.embed.set_thumbnail(url=thumb)
        next_title = catalog[self.next_id]["title"] if self.next_id else "Aucune"
        self.embed.add_field(name="Durée", value=f"00:00 / {_format_time(self.duration)}", inline=True)
        self.embed.add_field(name="Statut", value="▶️ Lecture en cours", inline=True)
        self.embed.add_field(name="Prochaine musique", value=next_title, inline=True)
        self.embed.add_field(name="Progression", value=self.bar(0), inline=False)

        if not self.embed_msg:
            self.embed_msg = await self.ctx.send(embed=self.embed, view=self)
        else:
            await self.embed_msg.edit(embed=self.embed, view=self)

        asyncio.create_task(self.progress_updater())

    async def next_song_safe(self):
        await asyncio.sleep(0.5)
        if self.next_id:
            await self.start_song(self.next_id)
        else:
            await self.start_song()

    async def progress_updater(self):
        while self.vc.is_connected():
            await asyncio.sleep(1)  # plus fluide
            if not self.vc.is_playing() or self.paused:
                continue
            elapsed = time.time() - self.start_time - self.elapsed_paused
            self.embed.set_field_at(0, name="Durée", value=f"{_format_time(elapsed)} / {_format_time(self.duration)}", inline=True)
            self.embed.set_field_at(3, name="Progression", value=self.bar(elapsed), inline=False)
            try:
                await self.embed_msg.edit(embed=self.embed, view=self)
            except discord.HTTPException:
                break

    def bar(self, elapsed, width=20):
        if not self.duration:
            return "▬" * width
        ratio = min(1.0, elapsed / self.duration)
        filled = int(width * ratio)
        return "🟩" * filled + "⬛" * (width - filled) + f" {int(ratio*100):>3d}%"

    # --- Boutons
    @discord.ui.button(label="⏯ Pause", style=discord.ButtonStyle.blurple)
    async def pause_resume(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.vc.is_playing():
            self.vc.pause()
            self.paused = True
            self.pause_start = time.time()  # moment où pause commence
            button.label = "▶️ Reprendre"
            self.embed.set_field_at(1, name="Statut", value="⏸ En pause", inline=True)
        else:
            self.vc.resume()
            self.paused = False
            self.elapsed_paused += time.time() - self.pause_start  # ajouter le temps de pause
            button.label = "⏯ Pause"
            self.embed.set_field_at(1, name="Statut", value="▶️ Lecture en cours", inline=True)
        await self.embed_msg.edit(embed=self.embed, view=self)

    @discord.ui.button(label="⏭ Skip", style=discord.ButtonStyle.green)
    async def skip(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.vc.is_playing() or self.paused:
            self.vc.stop()

    @discord.ui.button(label="⏹ Stop", style=discord.ButtonStyle.red)
    async def stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.vc.is_playing() or self.paused:
            self.vc.stop()
        self.paused = False
        self.embed.set_field_at(1, name="Statut", value="⏹ Arrêté", inline=True)
        await self.embed_msg.edit(embed=self.embed, view=self)
        
        # Déconnexion du bot après arrêt
        if self.vc.is_connected():
            await self.vc.disconnect()

@bot.command()
async def play_music(ctx):
    if ctx.author.voice is None or ctx.author.voice.channel is None:
        await ctx.send("🔊 Connectez-vous à un salon vocal.")
        return
    vc = discord.utils.get(bot.voice_clients, guild=ctx.guild)
    if not vc or not vc.is_connected():
        vc = await ctx.author.voice.channel.connect()

    view = PlayerView(ctx, vc)
    await view.start_song()

def _load_ado_catalog():
    if os.path.exists(CATALOG_FILE_ADO):
        with open(CATALOG_FILE_ADO, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def _save_ado_catalog(catalog):
    os.makedirs(os.path.dirname(CATALOG_FILE_ADO), exist_ok=True)
    with open(CATALOG_FILE_ADO, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)

def _yt_dlp_cmd():
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    import sys
    return [sys.executable, "-m", "yt_dlp"]

def _ensure_music_dir_ado():
    os.makedirs(MUSIC_DIR_ADO, exist_ok=True)

def _get_duration(path):
    try:
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", path
        ]
        proc = sp.run(cmd, capture_output=True, text=True)
        return float(proc.stdout.strip())
    except Exception:
        return None

def _format_time(s):
    if not s:
        return "??:??"
    s = int(s)
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"

@bot.command()
async def add_music_ado(ctx, music_id: str, *, url: str):
    """Télécharge une musique YouTube pour Ado"""
    _ensure_music_dir_ado()
    catalog = _load_ado_catalog()

    if music_id in catalog:
        await ctx.send(f"⚠️ L'ID `{music_id}` existe déjà.")
        return

    embed = discord.Embed(
        title=f"⬇️ Téléchargement de '{music_id}'",
        description=f"[Lien source]({url})",
        color=discord.Color.orange()
    )
    embed.set_footer(text="Préparation du téléchargement…")
    msg = await ctx.send(embed=embed)

    out_tpl = os.path.join(MUSIC_DIR_ADO, f"{music_id}.%(ext)s")
    prefix = _yt_dlp_cmd()

    # --- Métadonnées
    info_cmd = prefix + ["--dump-json", "--no-playlist", url]
    info = None
    try:
        proc = sp.run(info_cmd, capture_output=True, text=True, timeout=15)
        if proc.returncode == 0:
            info = json.loads(proc.stdout)
    except Exception:
        pass

    title = info.get("title") if info else music_id
    thumb = info.get("thumbnail") if info else None

    embed.title = f"🎵 {title}"
    if thumb:
        embed.set_thumbnail(url=thumb)
    embed.set_footer(text="Téléchargement en cours…")
    await msg.edit(embed=embed)

    # --- Téléchargement audio
    cmd = prefix + [
        "--no-playlist",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", out_tpl, url
    ]
    proc = sp.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        embed.color = discord.Color.red()
        embed.set_footer(text="❌ Erreur pendant le téléchargement.")
        await msg.edit(embed=embed)
        return

    # --- Sauvegarde
    files = list(pathlib.Path(MUSIC_DIR_ADO).glob(f"{music_id}.*"))
    if not files:
        embed.color = discord.Color.red()
        embed.set_footer(text="❌ Fichier non trouvé.")
        await msg.edit(embed=embed)
        return

    catalog[music_id] = {
        "path": str(files[0]),
        "source": url,
        "title": title,
        "thumbnail": thumb
    }
    _save_ado_catalog(catalog)

    embed.color = discord.Color.green()
    embed.set_footer(text="✅ Téléchargement terminé")
    await msg.edit(embed=embed)

class PlayerViewAdo(discord.ui.View):
    def __init__(self, ctx, vc):
        super().__init__(timeout=None)
        self.ctx = ctx
        self.vc = vc
        self.embed_msg = None
        self.embed = None
        self.current_id = None
        self.next_id = None
        self.start_time = None
        self.duration = None
        self.paused = False

    async def start_song(self, music_id=None):
        catalog = _load_ado_catalog()
        if not catalog:
            await self.ctx.send("❌ Aucune musique Ado disponible.")
            return

        if not music_id:
            music_id = random.choice(list(catalog.keys()))

        # --- Choix de la prochaine musique
        choices = [k for k in catalog.keys() if k != music_id]
        self.next_id = random.choice(choices) if choices else music_id

        meta = catalog[music_id]
        self.current_id = music_id
        fp = meta["path"]
        title = meta.get("title", music_id)
        url = meta.get("source", "")
        thumb = meta.get("thumbnail")
        self.duration = _get_duration(fp)
        self.start_time = time.time()

        if not self.vc.is_connected():
            await self.ctx.author.voice.channel.connect()

        src = discord.FFmpegPCMAudio(fp)
        self.vc.play(src, after=lambda e: asyncio.run_coroutine_threadsafe(self.next_song(), bot.loop))

        self.embed = discord.Embed(
            title=f"🎧 {title} (Ado)",
            description=f"[Ouvrir sur YouTube]({url})",
            color=discord.Color.from_rgb(255, 100, 100)
        )
        if thumb:
            self.embed.set_thumbnail(url=thumb)
        self.embed.add_field(name="Durée", value=f"00:00 / {_format_time(self.duration)}", inline=True)
        self.embed.add_field(name="Statut", value="▶️ Lecture en cours", inline=True)
        self.embed.add_field(name="Progression", value=self.bar(0), inline=False)
        self.embed.add_field(name="Prochaine musique", value=self.next_id, inline=False)

        if not self.embed_msg:
            self.embed_msg = await self.ctx.send(embed=self.embed, view=self)
        else:
            await self.embed_msg.edit(embed=self.embed, view=self)

        asyncio.create_task(self.progress_updater())

    async def next_song(self):
        await self.start_song(self.next_id)

    async def progress_updater(self):
        while self.vc.is_connected():
            await asyncio.sleep(5)
            if not self.vc.is_playing() or self.paused:
                continue
            elapsed = time.time() - self.start_time
            self.embed.set_field_at(0, name="Durée", value=f"{_format_time(elapsed)} / {_format_time(self.duration)}", inline=True)
            self.embed.set_field_at(2, name="Progression", value=self.bar(elapsed), inline=False)
            try:
                await self.embed_msg.edit(embed=self.embed, view=self)
            except discord.HTTPException:
                break

    def bar(self, elapsed, width=20):
        if not self.duration:
            return "▬" * width
        ratio = min(1.0, elapsed / self.duration)
        filled = int(width * ratio)
        return "🟩" * filled + "⬛" * (width - filled) + f" {int(ratio*100):>3d}%"

    # --- Boutons ----------------------------------------------------------
    @discord.ui.button(label="⏯ Pause", style=discord.ButtonStyle.blurple)
    async def pause_resume(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.vc.is_playing():
            self.vc.pause()
            self.paused = True
            button.label = "▶️ Reprendre"
            self.embed.set_field_at(1, name="Statut", value="⏸ En pause", inline=True)
        else:
            self.vc.resume()
            self.paused = False
            button.label = "⏯ Pause"
            self.embed.set_field_at(1, name="Statut", value="▶️ Lecture en cours", inline=True)
        await self.embed_msg.edit(embed=self.embed, view=self)

    @discord.ui.button(label="⏭ Skip", style=discord.ButtonStyle.green)
    async def skip(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.vc.is_playing() or self.paused:
            self.vc.stop()  # after lancera next_song automatiquement

    @discord.ui.button(label="⏹ Stop", style=discord.ButtonStyle.red)
    async def stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        if self.vc.is_playing() or self.paused:
            self.vc.stop()
        await self.vc.disconnect()
        self.paused = False
        self.embed.set_field_at(1, name="Statut", value="⏹ Arrêté", inline=True)
        await self.embed_msg.edit(embed=self.embed, view=self)


@bot.command()
async def play_music_ado(ctx):
    if ctx.author.voice is None or ctx.author.voice.channel is None:
        await ctx.send("🔊 Connectez-vous à un salon vocal.")
        return
    vc = discord.utils.get(bot.voice_clients, guild=ctx.guild)
    if not vc or not vc.is_connected():
        vc = await ctx.author.voice.channel.connect()

    view = PlayerViewAdo(ctx, vc)
    await view.start_song()


@bot.command(name="menu")
async def menu_command(ctx, day: str = None):
    if day is None:
        day_en = datetime.datetime.now().strftime("%A").lower()
        day = DAYS_FR.get(day_en, day_en)
    else:
        day = day.lower()

    menu = get_menu_for_day(day)
    if not menu:
        await ctx.send(f"Menu non disponible pour « {day} ».")
        return

    embed = discord.Embed(
        title=f"Menu du {day.capitalize()}",
        description="Voici le menu disponible au RU de Lens :",
        color=discord.Color.gold()
    )

    for section, items in menu.items():
        plats = "\n".join(f"• {p}" for p in items)
        embed.add_field(name=section, value=plats, inline=False)
    await ctx.send(embed=embed)

@tasks.loop(minutes=10)
async def send_menu_daily_task():
    await bot.wait_until_ready()
    today_str = datetime.date.today().isoformat()
    last_date = load_json(LAST_MENU_DATE_FILE).get("date")
    
    if last_date != today_str:
        channel = bot.get_channel(MENU_CHANNEL_ID)
        if channel:
            day_en = datetime.datetime.now().strftime("%A").lower()
            day = DAYS_FR.get(day_en, day_en)
            menu = get_menu_for_day(day)
            if menu:
                embed = discord.Embed(
                    title=f"Menu du {day.capitalize()}",
                    description="Voici le menu disponible au RU de Lens :",
                    color=discord.Color.gold()
                )
                for section, items in menu.items():
                    plats = "\n".join(f"• {p}" for p in items)
                    embed.add_field(name=section, value=plats, inline=False)
                await channel.send(embed=embed)
            else:
                await channel.send("Menu non disponible pour aujourd’hui.")
            
            save_json(LAST_MENU_DATE_FILE, {"date": today_str})

def get_stage_events():
    try:
        with open(STAGE_ICAL_FILE, "r", encoding="utf-8") as f:
            calendar = Calendar(f.read())
    except FileNotFoundError:
        return []

    events = list(calendar.events)
    events.sort(key=lambda e: e.begin)
    return events

@bot.command(name="prochain_stage")
async def prochain_stage(ctx):
    import pytz
    from ics import Calendar
    local_tz = pytz.timezone("Europe/Paris")
    now = datetime.datetime.now(local_tz)

    ICAL_FILE = STAGE_ICAL_FILE  

    with open(ICAL_FILE, "r", encoding="utf-8") as f:
        calendar = Calendar(f.read())

    events = [e for e in calendar.events if 'STAGESL3M1M2' in (e.categories or [])]

    upcoming_events = [e for e in events if e.begin.to('local').datetime > now]
    upcoming_events.sort(key=lambda e: e.begin)

    if not upcoming_events:
        await ctx.send("Aucune présentation de stage prévue prochainement.")
        return

    next_event = upcoming_events[0]
    start = next_event.begin.to('local').format("DD/MM/YYYY HH:mm")
    end = next_event.end.to('local').format("HH:mm")
    embed = discord.Embed(
        title="Prochain stage",
        description=f"{next_event.name}\nLieu : {next_event.location or 'Non précisé'}",
        color=discord.Color.green()
    )
    embed.add_field(name="Horaire", value=f"{start} - {end}", inline=True)
    await ctx.send(embed=embed)


@bot.command(name="moodle")
async def moodle(ctx):
    url = "https://moodle.univ-artois.fr"
    webbrowser.open(url)

@bot.command(name="github")
async def moodle(ctx):
    url = "https://github.com"
    webbrowser.open(url)

@bot.command(name="zimbra")
async def zimbra(ctx):
    """Ouvre Zimbra dans le navigateur."""
    url = "https://wmailetu.univ-artois.fr"
    webbrowser.open(url)

@bot.command(name="riot")
async def launch_riot(ctx):
    try:
        subprocess.Popen([r"C:\Riot Games\Riot Client\RiotClientServices.exe", "--launch-product=league_of_legends"])
        await ctx.send("Riot Client lancé !")
    except FileNotFoundError:
        await ctx.send("Impossible de lancer Riot Client : fichier introuvable.")

@bot.command(name="steam")
async def launch_steam(ctx):
    try:
        subprocess.Popen([r"C:\Program Files (x86)\Steam\Steam.exe"])
        await ctx.send("Steam lancé !")
    except FileNotFoundError:
        await ctx.send("Impossible de lancer Steam : fichier introuvable.")

@bot.command(name="youtube")
async def open_youtube(ctx, *, url: str = "https://www.youtube.com"):
    webbrowser.open(url, new=2) 

@bot.command(name="twitch")
async def open_twitch(ctx, *, url: str = "https://www.twitch.tv"):
    webbrowser.open(url, new=2)

@bot.command(name="open_page")
async def open_page(ctx):
    opera_path = r"C:\Users\PC\AppData\Local\Programs\Opera GX\opera.exe"  
    try:
        subprocess.Popen([opera_path, "--new-window", "opera://startpage"])
    except FileNotFoundError:
        await ctx.send("Impossible de trouver Opera à ce chemin : " + opera_path)

@bot.command(name="mon_site")
async def mon_site(ctx):
    url = "https://ndesumeur.github.io"
    webbrowser.open(url, new=2)

@bot.command(name="animesama")
async def animesama(ctx, *, nom_anime: str = None):

    base_url = "https://anime-sama.fr/catalogue"
    if nom_anime:
        anime_url = f"{base_url}/{nom_anime.replace(' ', '-').lower()}"
    else:
        anime_url = "https://anime-sama.fr"
    webbrowser.open(anime_url, new=2)
@bot.command(name="vscode")
async def vscode(ctx):
    """Ouvre VSCode sur Windows dans une nouvelle fenêtre."""
    if platform.system() != "Windows":
        await ctx.send("VSCode n’est supporté que sur Windows.")
        return

    try:
        possible_paths = [
            r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd",
            r"C:\Program Files\Microsoft VS Code\bin\code.cmd",
            r"C:\Program Files (x86)\Microsoft VS Code\bin\code.cmd",
        ]
        possible_paths = [os.path.expandvars(p) for p in possible_paths]
        vscode_cmd = next((p for p in possible_paths if os.path.exists(p)), None)

        if not vscode_cmd:
            await ctx.send("Impossible de trouver VSCode sur cette machine Windows.")
            return

        project_path = os.path.dirname(os.path.abspath(__file__))

        subprocess.Popen([vscode_cmd, project_path, "--new-window"])

        await ctx.send(f"VSCode a été ouvert dans une nouvelle fenêtre pour le projet : `{project_path}`")

    except Exception as e:
        await ctx.send(f"Erreur lors de l’ouverture de VSCode : {e}")
if __name__ == "__main__":
    bot.run(config.TOKEN)


