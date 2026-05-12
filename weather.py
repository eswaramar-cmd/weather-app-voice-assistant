# 🌦 SMART WEATHER APP GUI (LEVEL 8 PREMIUM UI - DATE + VOICE + CURRENT + 5 DAY FORECAST)
# Features:
# ✅ Premium Dark UI
# ✅ City + Date Search
# ✅ Voice Search
# ✅ AI Voice Response
# ✅ Current Weather
# ✅ Selected Date Weather
# ✅ 5 Day Forecast
# ✅ Weather Icon
# ✅ Weather Photo
# ✅ Better Layout

# Install:
# pip install SpeechRecognition pyttsx3 pyaudio pillow requests

import requests
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO
import webbrowser
import speech_recognition as sr
import pyttsx3

# ================= API KEY =================
API_KEY = "4583484ed38e56d3e4024f4efc639bd7"

# ================= TEXT TO SPEECH =================
engine = pyttsx3.init()

def speak(text):
    try:
        engine.say(text)
        engine.runAndWait()
    except:
        pass


# ================= VOICE SEARCH =================
def voice_search():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            voice_status.config(text="🎤 Listening...")
            root.update()

            recognizer.adjust_for_ambient_noise(source)
            audio = recognizer.listen(source, timeout=5)

            command = recognizer.recognize_google(audio).lower()

            voice_status.config(text=f"🎙 You said: {command}")

            if "in" in command:
                city = command.split("in")[-1].strip()

                city_entry.delete(0, tk.END)
                city_entry.insert(0, city)

                get_weather()

            else:
                voice_status.config(text="❌ Say like: weather in Hyderabad")

    except:
        voice_status.config(text="❌ Voice not recognized")


# ================= WEATHER FUNCTION =================
def get_weather():

    city = city_entry.get().strip()
    selected_date = date_entry.get().strip()

    if city == "":
        messagebox.showwarning("Input Error", "Please enter a city name")
        return

    if selected_date == "YYYY-MM-DD (Optional)":
        selected_date = ""

    current_url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"

    try:
        current_response = requests.get(current_url)
        forecast_response = requests.get(forecast_url)

        current_data = current_response.json()
        forecast_data = forecast_response.json()

    except:
        messagebox.showerror("Network Error", "Check internet connection")
        return

    if current_response.status_code != 200:
        messagebox.showerror("Error", "City not found")
        return

    city_name = current_data["name"]
    country = current_data["sys"]["country"]

    chosen_weather = None

    # ================= DATE SEARCH =================
    if selected_date != "":

        for item in forecast_data["list"]:
            forecast_date = item["dt_txt"].split(" ")[0]

            if forecast_date == selected_date:
                chosen_weather = item
                break

        if chosen_weather is None:
            messagebox.showerror(
                "Date Error",
                "Date not available.\nUse next 5 days only."
            )
            return

        weather_source = chosen_weather

    else:
        weather_source = current_data

    # ================= WEATHER DETAILS =================
    if selected_date == "":
        sunrise = datetime.fromtimestamp(
            current_data["sys"]["sunrise"]
        ).strftime("%I:%M %p")

        sunset = datetime.fromtimestamp(
            current_data["sys"]["sunset"]
        ).strftime("%I:%M %p")

    else:
        sunrise = "N/A"
        sunset = "N/A"

    temperature = weather_source["main"]["temp"]
    feels_like = weather_source["main"]["feels_like"]
    temp_min = weather_source["main"]["temp_min"]
    temp_max = weather_source["main"]["temp_max"]

    humidity = weather_source["main"]["humidity"]
    pressure = weather_source["main"]["pressure"]

    wind_speed = weather_source["wind"]["speed"]

    visibility = weather_source.get("visibility", 10000) / 1000

    condition = weather_source["weather"][0]["description"].lower()

    # ================= ICON =================
    icon_code = weather_source["weather"][0]["icon"]
    icon_url = f"https://openweathermap.org/img/wn/{icon_code}@4x.png"

    # ================= PHOTO =================
    if "clear" in condition:
        emoji = "☀"
        image_url = "https://picsum.photos/id/10/500/300"

    elif "cloud" in condition:
        emoji = "☁"
        image_url = "https://picsum.photos/id/1011/500/300"

    elif "rain" in condition:
        emoji = "🌧"
        image_url = "https://picsum.photos/id/1015/500/300"

    elif "thunderstorm" in condition:
        emoji = "⛈"
        image_url = "https://picsum.photos/id/1040/500/300"

    elif "snow" in condition:
        emoji = "❄"
        image_url = "https://picsum.photos/id/1036/500/300"

    elif "mist" in condition or "fog" in condition or "haze" in condition:
        emoji = "🌫"
        image_url = "https://picsum.photos/id/1020/500/300"

    else:
        emoji = "🌍"
        image_url = "https://picsum.photos/id/1003/500/300"

    # ================= WEATHER RESULT =================
    result = f"""
📍 City: {city_name}, {country}
📅 Selected Date: {selected_date if selected_date else 'Today'}

🌡 Temperature: {temperature}°C
🤗 Feels Like: {feels_like}°C
📉 Min Temp: {temp_min}°C
📈 Max Temp: {temp_max}°C

{emoji} Condition: {condition}

💧 Humidity: {humidity}%
🌬 Wind Speed: {wind_speed} m/s
📊 Pressure: {pressure} hPa
👀 Visibility: {visibility} km

🌅 Sunrise: {sunrise}
🌇 Sunset: {sunset}
"""
    weather_result.config(text=result)

    # ================= SPEAK =================
    speak(
        f"The weather in {city_name} is {condition}. "
        f"Temperature is {temperature} degree Celsius."
    )

    # ================= WEATHER ICON =================
    try:
        icon_response = requests.get(icon_url)
        icon_img = Image.open(BytesIO(icon_response.content))
        icon_img = icon_img.resize((100, 100))

        icon_photo = ImageTk.PhotoImage(icon_img)

        icon_image_label.config(image=icon_photo)
        icon_image_label.image = icon_photo

    except:
        pass

    # ================= WEATHER PHOTO =================
    try:
        image_response = requests.get(image_url, stream=True)

        weather_img = Image.open(image_response.raw)
        weather_img = weather_img.resize((350, 250))

        weather_photo = ImageTk.PhotoImage(weather_img)

        weather_photo_label.config(image=weather_photo)
        weather_photo_label.image = weather_photo

    except:
        pass

    # ================= FORECAST =================
    forecast_result = "📅 NEXT 5 DAYS\n\n"

    shown_dates = []

    for item in forecast_data["list"]:

        date = item["dt_txt"].split(" ")[0]
        time = item["dt_txt"].split(" ")[1]

        if time == "12:00:00" and date not in shown_dates:

            temp = item["main"]["temp"]
            cond = item["weather"][0]["description"]

            forecast_result += (
                f"📆 {date}\n"
                f"🌡 {temp}°C\n"
                f"☁ {cond}\n"
                f"------------------\n"
            )

            shown_dates.append(date)

        if len(shown_dates) == 5:
            break

    forecast_label.config(text=forecast_result)

    # ================= LINK =================
    icon_link.config(
        text="🖼 Open Weather Icon",
        fg="#38bdf8",
        cursor="hand2"
    )

    icon_link.bind(
        "<Button-1>",
        lambda e: webbrowser.open(icon_url)
    )


# ================= GUI =================
root = tk.Tk()
root.title("🌦 Smart Weather App AI")
root.geometry("1500x950")
root.config(bg="#0f172a")


# ================= TITLE =================
title_label = tk.Label(
    root,
    text="🌦 SMART WEATHER APP + VOICE AI",
    font=("Helvetica", 28, "bold"),
    bg="#0f172a",
    fg="#38bdf8"
)
title_label.pack(pady=20)


# ================= INPUT FRAME =================
input_frame = tk.Frame(root, bg="#0f172a")
input_frame.pack(pady=10)


# City Entry
city_entry = tk.Entry(
    input_frame,
    font=("Helvetica", 16),
    width=25,
    justify="center",
    bd=3,
    relief="groove",
    bg="#e2e8f0",
    fg="#0f172a"
)
city_entry.grid(row=0, column=0, padx=10)


# Date Entry
date_entry = tk.Entry(
    input_frame,
    font=("Helvetica", 14),
    width=20,
    justify="center",
    bd=3,
    relief="groove",
    bg="#e2e8f0",
    fg="#0f172a"
)
date_entry.insert(0, "YYYY-MM-DD (Optional)")
date_entry.grid(row=0, column=1, padx=10)


# ================= BUTTON FRAME =================
button_frame = tk.Frame(root, bg="#0f172a")
button_frame.pack(pady=20)


# Search Button
search_button = tk.Button(
    button_frame,
    text="Get Weather",
    font=("Helvetica", 15, "bold"),
    command=get_weather,
    bg="#2563eb",
    fg="white",
    padx=20,
    pady=10,
    bd=0
)
search_button.grid(row=0, column=0, padx=15)


# Voice Button
voice_button = tk.Button(
    button_frame,
    text="🎤 Voice Search",
    font=("Helvetica", 15, "bold"),
    command=voice_search,
    bg="#16a34a",
    fg="white",
    padx=20,
    pady=10,
    bd=0
)
voice_button.grid(row=0, column=1, padx=15)


# ================= VOICE STATUS =================
voice_status = tk.Label(
    root,
    text="",
    font=("Helvetica", 12, "italic"),
    bg="#0f172a",
    fg="#facc15"
)
voice_status.pack(pady=5)


# ================= ICON =================
icon_image_label = tk.Label(
    root,
    bg="#0f172a"
)
icon_image_label.pack(pady=10)


# ================= MAIN FRAME =================
main_frame = tk.Frame(root, bg="#0f172a")
main_frame.pack(pady=25)


# Forecast Panel
forecast_label = tk.Label(
    main_frame,
    text="📅 5 Day Forecast",
    font=("Helvetica", 13, "bold"),
    bg="#fef3c7",
    fg="#78350f",
    justify="left",
    bd=3,
    relief="ridge",
    padx=20,
    pady=20,
    width=25,
    height=25
)
forecast_label.grid(row=0, column=0, padx=20, sticky="n")


# Weather Panel
weather_result = tk.Label(
    main_frame,
    text="Enter city + optional date",
    font=("Helvetica", 13),
    bg="#1e293b",
    fg="white",
    justify="left",
    bd=3,
    relief="ridge",
    padx=25,
    pady=25,
    width=40,
    height=25
)
weather_result.grid(row=0, column=1, padx=20, sticky="n")


# Photo Panel
weather_photo_label = tk.Label(
    main_frame,
    bg="#0f172a",
    bd=3,
    relief="ridge"
)
weather_photo_label.grid(row=0, column=2, padx=20, sticky="n")


# ================= ICON LINK =================
icon_link = tk.Label(
    root,
    text="",
    font=("Helvetica", 12, "underline"),
    bg="#0f172a",
    fg="#38bdf8",
    cursor="hand2"
)
icon_link.pack(pady=10)


# ================= FOOTER =================
footer_label = tk.Label(
    root,
    text="Built with Python + Tkinter + OpenWeather API + Voice AI",
    font=("Helvetica", 10),
    bg="#0f172a",
    fg="#94a3b8"
)
footer_label.pack(side="bottom", pady=15)


# ================= RUN =================
root.mainloop()