import sys
import json
import requests

BASE_URL = "https://pokeapi.co/api/v2/"


def fetch_pokemon_data(pokemon_identifier):

    identifier = pokemon_identifier.strip().lower()
    if not identifier:
        return None, None

    print(f"Fetching data for: {identifier}...")

    try:
        pokemon_url = f"{BASE_URL}pokemon/{identifier}"
        response = requests.get(pokemon_url)
        response.raise_for_status()
        pokemon_data = response.json()

        species_url = pokemon_data['species']['url']
        species_response = requests.get(species_url)
        species_response.raise_for_status()
        species_data = species_response.json()

        pokemon_id = pokemon_data['id']
        abilities = [ability['ability']['name'] for ability in pokemon_data['abilities']]
        types = [type_info['type']['name'] for type_info in pokemon_data['types']]
        is_legendary = species_data.get('is_legendary', False)
        is_mythical = species_data.get('is_mythical', False)

        pokemon_name = pokemon_data['name'].capitalize()

        filtered_data = {
            "ID": pokemon_id,
            "Abilities": abilities,
            "Types": types,
            "Is Legendary": is_legendary,
            "Is Mythical": is_mythical
        }

        return pokemon_name, filtered_data

    except requests.exceptions.HTTPError as err:
        print(f"  -> Error: Could not find Pokémon '{identifier}'. Skipping. ({err})")
        return None, None
    except requests.exceptions.RequestException as err:
        print(f"  -> Error: A network error occurred for '{identifier}'. Skipping. ({err})")
        return None, None


def main():

    if len(sys.argv) > 1:
        input_filename = sys.argv[1]
    else:
        input_filename = 'pokemon.txt'
        print(f"No input file provided. Defaulting to '{input_filename}'.")


    try:
        with open(input_filename, 'r') as f:
            pokemon_list = f.readlines()
    except IOError as e:
        print(f"Error reading file '{input_filename}': {e}")
        sys.exit(1)

    all_pokemon_data = {}
    for pokemon_identifier in pokemon_list:
        name, data = fetch_pokemon_data(pokemon_identifier)
        if name and data:
            all_pokemon_data[name] = data

    output_filename = 'pokemon_data.json'
    try:
        with open(output_filename, 'w') as f:
            json.dump(all_pokemon_data, f, indent=4)
        print(f"\nSuccessfully extracted data for {len(all_pokemon_data)} Pokémon.")
        print(f"Output saved to '{output_filename}'.")
    except IOError as e:
        print(f"Error writing to file '{output_filename}': {e}")


if __name__ == "__main__":
    main()

