import json
import requests
import folium
import os
from dotenv import load_dotenv
from geopy import distance


def fetch_coordinates(apikey, address):
    base_url = "https://geocode-maps.yandex.ru/1.x"
    response = requests.get(base_url, params={
        "geocode": address,
        "apikey": apikey,
        "format": "json",
    })
    response.raise_for_status()
    found_places = response.json()['response']['GeoObjectCollection']['featureMember']

    if not found_places:
        return None

    most_relevant = found_places[0]
    lon, lat = most_relevant['GeoObject']['Point']['pos'].split(" ")
    return lon, lat


def distance_cof(coord):
    return coord['distance']


def search(adress_people):
    load_dotenv()
    apikey = os.getenv("APIKEY")
    with open("coffee.json", "r", encoding='CP1251') as my_file:
        file_contents = my_file.read()
    file_content_list = json.loads(file_contents)
    dlist = []
    coords_people = fetch_coordinates(apikey, adress_people)[::-1]

    for all_coffee in file_content_list:
        dlist.append({
            'title': all_coffee['Name'],
            'distance': distance.distance
            (coords_people,
                (all_coffee['Latitude_WGS84'],
                    all_coffee['Longitude_WGS84'])).km,
            'latitude': all_coffee['Latitude_WGS84'],
            'longitude': all_coffee['Longitude_WGS84']
            })

    m = folium.Map(location=coords_people, zoom_start=15)
    folium.Marker(
        location=coords_people,
        tooltip="Вы здесь",
        popup="Timberline Lodge",
        icon=folium.Icon(color="blue"),
    ).add_to(m)

    for coord_map in sorted(dlist, key=distance_cof)[:5]:
        folium.Marker(
            location=(coord_map['latitude'], coord_map['longitude']),
            tooltip=coord_map['title'],
            popup="Timberline Lodge",
            icon=folium.Icon(color='green'),
        ).add_to(m)
    m.save("index.html")


def main():
    adress_people = input('Где Вы находетесь? ')
    search(adress_people)


if __name__ == '__main__':
    main()
