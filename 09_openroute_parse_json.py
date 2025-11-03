import requests
import json
from config import OPENROUTE_API_KEY

directions_api = "https://api.openrouteservice.org/v2/directions/driving-car"
geocode_api = "https://api.openrouteservice.org/geocode/search?"
key = OPENROUTE_API_KEY 

# Unit conversion functions
def meters_to_kilometers(meters):
    """Convert meters to kilometers"""
    return meters / 1000

def meters_to_miles(meters):
    """Convert meters to miles"""
    return meters / 1609.34

def seconds_to_hours_minutes(seconds):
    """Convert seconds to hours and minutes"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    return hours, minutes

def geocode_address(address):
    url = f"{geocode_api}api_key={key}&text={address}"
    response = requests.get(url)
    if response.status_code == 200:
        json_data = response.json()
        if json_data["features"]:
            coords = json_data["features"][0]["geometry"]["coordinates"]
            print(f"Geocoded coordinates for '{address}': {coords}")  # Debugging
            if -90 <= coords[1] <= 90 and -180 <= coords[0] <= 180:
                return coords
            else:
                print(f"Error: Invalid coordinates for address '{address}'")
                return None
        else:
            print(f"Error: No results found for address '{address}'")
            return None
    else:
        print(f"Error: {response.status_code} - {response.text}")
        return None

while True:
    orig = input("Starting Location: ")
    if orig == "quit" or orig == "q":
        break
    dest = input("Destination: ")
    if dest == "quit" or dest == "q":
        break

    # Geocode the addresses
    orig_coords = geocode_address(orig)
    dest_coords = geocode_address(dest)

    if not orig_coords or not dest_coords:
        print("Unable to geocode one or both addresses. Please try again.\n")
        continue

    # Construct the JSON body for the POST request
    body = {
        "coordinates": [orig_coords, dest_coords]
    }

    # Make the POST request
    headers = {
        "Authorization": key,  # Use your API key as the authorization token
        "Content-Type": "application/json"
    }
    response = requests.post(directions_api, headers=headers, json=body)
    json_data = response.json()
    print(json_data)  # Debugging

    if response.status_code == 200:
        if 'routes' in json_data and json_data['routes']:
            route = json_data['routes'][0]
            if 'segments' in route and route['segments']:
                segment = route['segments'][0]
                print("\nAPI Status: Successful route call.\n")
                print("=============================================")
                print(f"Directions from {orig} to {dest}")

                # Extract trip duration and distance
                duration = segment.get('duration', 'N/A')
                distance = segment.get('distance', 'N/A')

                # Display duration with conversion
                if duration != 'N/A':
                    hours, minutes = seconds_to_hours_minutes(duration)
                    print(f"Trip Duration: {hours} hours {minutes} minutes ({duration} seconds)")
                else:
                    print(f"Trip Duration: {duration}")

                # Display distance with conversion
                if distance != 'N/A':
                    km = meters_to_kilometers(distance)
                    miles = meters_to_miles(distance)
                    print(f"Distance: {km:.2f} kilometers / {miles:.2f} miles ({distance} meters)")
                else:
                    print(f"Distance: {distance}")
                
                print("=============================================")

                # Extract and print step-by-step directions
                if 'steps' in segment:
                    for step in segment['steps']:
                        instruction = step.get('instruction', 'N/A')
                        step_distance = step.get('distance', 'N/A')
                        
                        # Convert step distance
                        if step_distance != 'N/A':
                            step_km = meters_to_kilometers(step_distance)
                            step_miles = meters_to_miles(step_distance)
                            print(f"{instruction} ({step_km:.2f} km / {step_miles:.2f} mi / {step_distance} meters)")
                        else:
                            print(f"{instruction} ({step_distance} meters)")
                else:
                    print("No step-by-step directions available.")

                print("=============================================\n")
            else:
                print("Error: No segments found in the route.")
        else:
            print("Error: No routes found in the response.")
    else:
        print(f"Error: {response.status_code} - {response.text}")