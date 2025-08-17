import pandas as pd
import os


def load_data(file_path: str) -> pd.DataFrame:
    """
    Load data from a JSON file containing Spotify extended playback data. into a Pandas DataFrame.
    :param file_path:
    :return:
    """
    # Load the entire JSON file into a DataFrame
    df: pd.DataFrame = pd.read_json(file_path)

    # Convert the 'ts' column to a datetime type
    df['ts'] = pd.to_datetime(df['ts'], utc=True)

    # Select a subset of columns you are interested in
    columns_of_interest = [
        'ts',
        'platform',
        'ms_played',
        'master_metadata_track_name',
        'master_metadata_album_artist_name',
        'master_metadata_album_album_name',
        'spotify_track_uri',
        'conn_country',
        'shuffle',
        'skipped'
    ]
    return df[columns_of_interest]


def load_files(folder_path: str) -> pd.DataFrame:
    """
    Load all JSON files in a specified folder into a single DataFrame.
    :param folder_path:
    :return:
    """
    # List all JSON files in the folder
    json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]
    # Initialize an empty list to store DataFrames
    dfs = []
    # Loop through each JSON file and load it into a DataFrame
    for file_name in json_files:
        try:
            df = load_data(folder_path + '/' + file_name)
            dfs.append(df)
        except Exception as e:
            print(f"Error processing {file_name}: {e}")
    # Concatenate all DataFrames into one
    return pd.concat(dfs, ignore_index=True)
