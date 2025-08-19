import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.axes import Axes
from matplotlib.ticker import FuncFormatter
from pandas import Series


def most_skipped_songs(df: pd.DataFrame, year: int = None) -> None:
    """
    Find the songs that have been skipped the most.

    :param df: DataFrame containing Spotify extended playback data.
    :param year: optional year to filter the data by
    """
    plt.figure(figsize=(10, 6))

    if year:
        df = filter_by_year(df, year)
        plt.title(f'Most Skipped Songs in {year}')
    else:
        plt.title('Most Skipped Songs')

    # Create a combined column for artist and track name. This is necessary
    df['combined_artist_track'] = df['master_metadata_album_artist_name'] + ': ' + df['master_metadata_track_name']

    # Filter rows where 'skipped' is True
    skipped_songs_df = df[df['skipped'] == True]

    #  Group by 'spotify_track_uri' and combined_artist_track and count the number of skips for them
    skip_counts = skipped_songs_df.groupby(['spotify_track_uri', 'combined_artist_track']).size().reset_index(
        name='skip_count')

    # Sort the results to see the most skipped songs first.
    skip_counts_sorted = skip_counts.sort_values(by='skip_count', ascending=False)

    plt.ylabel('Track Name')
    plt.xlabel('Number of Skips')
    sns.barplot(y='combined_artist_track', x='skip_count', data=skip_counts_sorted.head(25))
    plt.tight_layout()
    plt.show()


def most_played_songs(df: pd.DataFrame, year: int = None) -> None:
    """
    Find the songs that have been played the most.

    :param df: DataFrame containing Spotify extended playback data.
    :param year: optional year to filter the data by
    """

    plt.figure(figsize=(10, 6))

    if year:
        df = filter_by_year(df, year)
        plt.title(f'Most Played Songs in {year}')
    else:
        plt.title('Most Played Songs')

    # Create a combined column for artist and track name. This is necessary
    df['combined_artist_track'] = df['master_metadata_album_artist_name'] + ': ' + df['master_metadata_track_name']

    total_ms_played = df.groupby('combined_artist_track')['ms_played'].sum().reset_index(name='total_ms_played')

    # Step 3: Sort the results in descending order to see the most played songs first.
    most_played_songs_df = total_ms_played.sort_values(by='total_ms_played', ascending=False)

    plt.ylabel('Track Name')
    plt.xlabel('Time played')
    ax: Axes = sns.barplot(y='combined_artist_track', x='total_ms_played', data=most_played_songs_df.head(25))
    apply_time_formatter(ax, axis="x")
    plt.tight_layout()
    plt.show()


def total_plays_by_time_of_day(df: pd.DataFrame, timezone: str = 'Europe/Berlin', year: int = None) -> None:
    """
    This function calculates the total number of plays for each hour of the day and plots the results.
    :param timezone: timezone to use for the analysis. Default is 'Europe/Berlin'.
    :param df: DataFrame containing Spotify extended playback data.
    :param year: optional year to filter the data by
    """
    plt.figure(figsize=(10, 6))

    if year:
        df = filter_by_year(df, year)
        plt.title(f'Total plays by hour of day in {year}')
    else:
        plt.title('Total plays by hour of day')

    # Convert the timestamp to a datetime object and extract the hour of the day.
    df['ts'] = convert_to_timezone(df['ts'], timezone)
    df['hour_of_day'] = df['ts'].dt.hour

    # Group by hour of day and count the total plays.
    plays_by_hour = df.groupby('hour_of_day').size().reset_index(name='total_plays')

    plt.ylabel('Total plays')
    plt.xlabel('Hour of day')
    sns.barplot(y='total_plays', x='hour_of_day', data=plays_by_hour)
    plt.tight_layout()
    plt.show()


def total_plays_by_day_of_week(df: pd.DataFrame, timezone: str = 'Europe/Berlin', year: int = None) -> None:
    """
    This function calculates the total number of plays for each day of the week and plots the results.
    :param timezone: timezone to use for the analysis. Default is 'Europe/Berlin'.
    :param df: DataFrame containing Spotify extended playback data.
    :param year: optional year to filter the data by
    """
    plt.figure(figsize=(10, 6))

    if year:
        df = filter_by_year(df, year)
        plt.title(f'Total plays by day of week in {year}')
    else:
        plt.title('Total plays by day of week')

    # Convert timestamp to correct timezone and extract the day of the week
    df['ts'] = convert_to_timezone(df['ts'], timezone)
    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df['day_of_week'] = df['ts'].dt.day_name().astype('category').cat.set_categories(weekday_order)

    plays_by_day_of_week = df.groupby('day_of_week', observed=False).size().reset_index(name='total_plays')

    plt.ylabel('Total plays')
    plt.xlabel('Day of week')
    sns.barplot(y='total_plays', x='day_of_week', data=plays_by_day_of_week)
    plt.tight_layout()
    plt.show()


def platforms_distribution(df: pd.DataFrame, year: int = None) -> None:
    """
    Plot the distribution of platforms in the dataset.
    :param year: optional year to filter the data by
    :param df:
    """
    plt.figure(figsize=(12, 8))

    if year:
        df = filter_by_year(df, year)
        plt.title(f'Platform distribution in {year}')
    else:
        plt.title('Platform distribution')

    # Group the data by 'platform' and count the number of plays for each platform
    platform: pd.DataFrame = df.groupby('platform').size().reset_index(name='total_plays')

    # Group small values in other category
    platform = group_small_slices_df(platform, 'platform', 'total_plays')

    plt.pie(platform['total_plays'], labels=platform['platform'])
    plt.tight_layout()
    plt.show()


def playtime_by_year(df: pd.DataFrame) -> None:
    """
    Plot the playtime distribution by year.
    :param df: DataFrame containing the data
    """
    plt.figure(figsize=(10, 6))

    # Group the data by 'year' and calculate the total playtime for each year
    df['year'] = df['ts'].dt.year
    total_ms_played = df.groupby('year')['ms_played'].sum().reset_index(name='total_ms_played')

    # Step 3: Sort the results in descending order to see the most played songs first.
    most_played_songs_df = total_ms_played.sort_values(by='year', ascending=False)

    plt.title('Total playtime by year')
    plt.ylabel('Year')
    plt.xlabel('Time played')
    ax: Axes = sns.barplot(x='year', y='total_ms_played', data=most_played_songs_df)
    apply_time_formatter(ax, axis="y")
    plt.tight_layout()
    plt.show()


# HELPER FUNCTIONS

def apply_time_formatter(ax: Axes, axis: str = "y") -> None:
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


def group_small_slices_df(df: pd.DataFrame, category_col: str, value_col: str, threshold: float = 0.05,
                          other_label: str = "Other") -> pd.DataFrame:
    """
    Group slices of a pie chart below a percentage threshold into one category.

    :param df: DataFrame containing the data.
    :type df: pd.DataFrame
    :param category_col: Column name containing category labels.
    :type category_col: str
    :param value_col: Column name containing numeric values.
    :type value_col: str
    :param threshold: Minimum fraction (0–1). Categories smaller than this are grouped. Default is 0.05.
    :type threshold: float
    :param other_label: Label for the grouped category. Default is "Other".
    :type other_label: str
    :return: A DataFrame with the grouped categories and their values, ready for plotting.
    :rtype: pd.DataFrame
    """
    total = df[value_col].sum()
    df = df.copy()
    df["fraction"] = df[value_col] / total

    small = df["fraction"] < threshold
    if small.any():
        other_sum = df.loc[small, value_col].sum()
        grouped = df.loc[~small, [category_col, value_col]]
        grouped = pd.concat([grouped, pd.DataFrame({category_col: [other_label], value_col: [other_sum]})],
                            ignore_index=True)
    else:
        grouped = df[[category_col, value_col]]

    return grouped


def convert_to_timezone(series: Series, timezone: str) -> Series:
    """
    Convert a series to the given timezone
    :param series: series to convert
    :param timezone: timezone to convert to
    :return: converted time series
    """
    return series.dt.tz_convert(timezone)


def filter_by_year(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """
    Filter a dataframe by year
    :param df: dataframe to filter
    :param year: year to filter by
    :return: filtered dataframe (as a copy, not a view)
    """
    return df[df['ts'].dt.year == year].copy()
