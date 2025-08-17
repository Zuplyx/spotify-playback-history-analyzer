import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.ticker import FuncFormatter


def most_skipped_songs(df: pd.DataFrame) -> None:
    """
    Find the songs that have been skipped the most.

    :param df: DataFrame containing Spotify extended playback data.
    """

    # Create a combined column for artist and track name. This is necessary
    df['combined_artist_track'] = df['master_metadata_album_artist_name'] + ': ' + df['master_metadata_track_name']

    # Filter rows where 'skipped' is True
    skipped_songs_df = df[df['skipped'] == True]

    #  Group by 'spotify_track_uri' and combined_artist_track and count the number of skips for them
    skip_counts = skipped_songs_df.groupby(['spotify_track_uri', 'combined_artist_track']).size().reset_index(
        name='skip_count')

    # Sort the results to see the most skipped songs first.
    skip_counts_sorted = skip_counts.sort_values(by='skip_count', ascending=False)

    plt.figure(figsize=(10, 6))
    plt.title('Most Skipped Songs')
    plt.ylabel('Track Name')
    plt.xlabel('Number of Skips')
    sns.barplot(y='combined_artist_track', x='skip_count', data=skip_counts_sorted.head(25))
    plt.tight_layout()
    plt.show()


def most_played_songs(df: pd.DataFrame) -> None:
    """
    Find the songs that have been played the most.

    :param df: DataFrame containing Spotify extended playback data.
    """

    # Create a combined column for artist and track name. This is necessary
    df['combined_artist_track'] = df['master_metadata_album_artist_name'] + ': ' + df['master_metadata_track_name']

    total_ms_played = df.groupby('combined_artist_track')['ms_played'].sum().reset_index(name='total_ms_played')

    # Step 3: Sort the results in descending order to see the most played songs first.
    most_played_songs_df = total_ms_played.sort_values(by='total_ms_played', ascending=False)

    plt.figure(figsize=(10, 6))
    plt.title('Most Played Songs')
    plt.ylabel('Track Name')
    plt.xlabel('Time played')
    ax: Axes = sns.barplot(y='combined_artist_track', x='total_ms_played', data=most_played_songs_df.head(25))
    apply_time_formatter(ax, axis="x")
    plt.tight_layout()
    plt.show()


def total_plays_by_time_of_day(df, timezone='Europe/Berlin') -> None:
    """
    This function calculates the total number of plays for each hour of the day and plots the results.
    :param timezone: timezone to use for the analysis. Default is 'Europe/Berlin'.
    :param df: DataFrame containing Spotify extended playback data.
    """
    # Convert the timestamp to a datetime object and extract the hour of the day.
    df['hour_of_day'] = df['ts'].dt.tz_convert(timezone).dt.hour

    # Group by hour of day and count the total plays.
    plays_by_hour = df.groupby('hour_of_day').size().reset_index(name='total_plays')

    plt.figure(figsize=(10, 6))
    plt.title('Total plays by hour of day')
    plt.ylabel('Total plays')
    plt.xlabel('Hour of day')
    sns.barplot(y='total_plays', x='hour_of_day', data=plays_by_hour)
    plt.tight_layout()
    plt.show()


def total_plays_by_day_of_week(df, timezone='Europe/Berlin') -> None:
    """
    This function calculates the total number of plays for each day of the week and plots the results.
    :param timezone: timezone to use for the analysis. Default is 'Europe/Berlin'.
    :param df: DataFrame containing Spotify extended playback data.
    """
    # Convert timestamp to datetime and extract the day of the week
    df['day_of_week'] = df['ts'].dt.tz_convert(timezone).dt.day_name()

    # Convert the 'day_of_week' column to a categorical type with ordered categories
    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df['day_of_week'] = pd.Categorical(df['day_of_week'], categories=weekday_order, ordered=True)

    plays_by_day_of_week = df.groupby('day_of_week', observed=False).size().reset_index(name='total_plays')

    plt.figure(figsize=(10, 6))
    plt.title('Total plays by day of week')
    plt.ylabel('Total plays')
    plt.xlabel('Day of week')
    sns.barplot(y='total_plays', x='day_of_week', data=plays_by_day_of_week)
    plt.tight_layout()
    plt.show()


def apply_time_formatter(ax: Axes, axis: str="y") -> None:
    """
    Apply a global time formatter (s, m, h) to a matplotlib axis containing millisecond values.

    :param ax: The axes object to format.
    :param axis: "y" (default) or "x" — which axis to format.
    """
    # Choose which axis to inspect
    if axis == "y":
        _, max_val = ax.get_ylim()
        target_axis = ax.yaxis
    else:
        _, max_val = ax.get_xlim()
        target_axis = ax.xaxis

    # Decide unit globally
    if max_val < 60_000:  # less than 1 minute
        scale, unit = 1000, "s"
    elif max_val < 3_600_000:  # less than 1 hour
        scale, unit = 60_000, "m"
    else:
        scale, unit = 3_600_000, "h"

    def _formatter(val, _) -> str:
        return f"{val / scale:.1f}{unit}"

    target_axis.set_major_formatter(FuncFormatter(_formatter))

    # Also update axis label
    if axis == "y":
        ax.set_ylabel(f"Time ({unit})")
    else:
        ax.set_xlabel(f"Time ({unit})")
