import requests
import json
import http.server
import socketserver


BASE_URL = "https://pokeapi.co/api/v2/"
OUTPUT_FILENAME = "type_chart.json"


def generate_type_chart():

    print("Starting the type chart generation process...")

    try:
        print("Fetching all Pokémon types...")
        types_response = requests.get(f"{BASE_URL}type")
        types_response.raise_for_status()
        all_types_results = [
            t for t in types_response.json().get('results', [])
            if t['name'] not in ['shadow', 'unknown']
        ]
        type_names = sorted([t['name'] for t in all_types_results])
        print(f"Found {len(type_names)} types: {', '.join(type_names)}")

        type_chart = {
            defending_type: {
                attacking_type: 1.0 for attacking_type in type_names
            } for defending_type in type_names
        }

        print("\nFetching damage relations for each type...")
        for i, type_info in enumerate(all_types_results):
            attacking_type_name = type_info['name']
            print(f"  ({i + 1}/{len(all_types_results)}) Processing: {attacking_type_name.capitalize()}")

            type_details_response = requests.get(type_info['url'])
            type_details_response.raise_for_status()
            relations = type_details_response.json()['damage_relations']

            for defending_type in relations.get('double_damage_to', []):
                defending_type_name = defending_type['name']
                if defending_type_name in type_chart:
                    type_chart[defending_type_name][attacking_type_name] = 2.0

            for defending_type in relations.get('half_damage_to', []):
                defending_type_name = defending_type['name']
                if defending_type_name in type_chart:
                    type_chart[defending_type_name][attacking_type_name] = 0.5

            for defending_type in relations.get('no_damage_to', []):
                defending_type_name = defending_type['name']
                if defending_type_name in type_chart:
                    type_chart[defending_type_name][attacking_type_name] = 0.0

        print(f"\nSaving the type chart to '{OUTPUT_FILENAME}'...")
        with open(OUTPUT_FILENAME, 'w') as f:
            json.dump(type_chart, f, indent=4)

        print("\nType chart generation complete!")
        print(f"The file '{OUTPUT_FILENAME}' has been created with the full type effectiveness matrix.")
        return True

    except requests.exceptions.HTTPError as err:
        print(f"\nError: A network error occurred during an API call. ({err})")
        return False
    except requests.exceptions.RequestException as err:
        print(f"\nError: A network connection issue occurred. Please check your internet. ({err})")
        return False
    except IOError as e:
        print(f"Error writing to file '{OUTPUT_FILENAME}': {e}")
        return False


def start_server(port=8000):
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"\nServing files at http://localhost:{port}")
        print(f"You can access the type chart at http://localhost:{port}/{OUTPUT_FILENAME}")
        print("Press Ctrl+C to stop the server.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
            httpd.server_close()


if __name__ == "__main__":
    if generate_type_chart():
        start_server()

