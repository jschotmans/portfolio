import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import logging
from matplotlib.ticker import MaxNLocator
from matplotlib.lines import Line2D
from kaggle.kaggle_data.connect_to_az_sql_db import get_azure_sql_data


# Get the logger configuration from main.py
logger = logging.getLogger(__name__)


#--------------------------------------
# define class ElectricityProceAnalyzer
#--------------------------------------


class ElectricityPriceAnalyzer:

  def __init__(self, 
               sql_df: pd.DataFrame
               ):
    
    self.sql_df = sql_df

  def interannual_trend(self, 
                        chosen_state: str
                        ):

    try:

      logger.info(f"Processing interannual line graph for state {chosen_state}...")

      # 1. Make copy of the sql_df
      sql_df = self.sql_df.copy()

      # 2. Filter the DataFrame for user-given state using Pandas logic 
      df_filtered = sql_df[sql_df['stateDescription'] == chosen_state]

      if df_filtered.empty:
        raise ValueError(f"No data found for state: {chosen_state}")

      # 3. Return the filtered result via __visualisation method
      return self.__visualisation_interannual_trend(df_filtered, chosen_state)

    except Exception as e:
      logger.info(f'An unexpected error occured during state filtering for interannual trend analysis: {e}.')
      raise


  def __visualisation_interannual_trend(self,
                      df: pd.DataFrame,
                      chosen_state: str):

    try:

      #---------------
      # Visualisation
      #---------------

      # Prepare data
      df_melted = df.melt(id_vars=['year', 'sectorName'],
                          value_vars=['avg_nominal_price_per_kwh', 'avg_real_price_per_kwh'],
                          var_name='Price Category', value_name='Price')
      

      # Plot
      # Relplot returns a FacetGrid object (g)
      g = sns.relplot(
          data=df_melted,
          x='year', y='Price',
          hue='Price Category',
          style='Price Category',
          col='sectorName',
          col_wrap=2,
          kind='line',
          markers=True,
          height=4.5, aspect=1.2,
          facet_kws={'sharey': True},
          legend=False, # a custom legend is created later
          errorbar= None
      )


      # Clean up the titles of the subplots
      g.set_titles(row_template="{row_name}", col_template="{col_name}")
      for ax in g.axes.flat:
          ax.set_title(ax.get_title().title(), style='italic', fontsize=12)

      # Apply Grids and Ticks to every subplot
      for ax in g.axes.flat:
          ax.minorticks_on()
          ax.grid(which='major', linestyle='-', linewidth='0.5', color='gray', alpha=0.3)
          ax.grid(which='minor', linestyle=':', linewidth='0.5', color='lightgray', alpha=0.2)
          ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6)) # Fewer x-ticks to avoid overlap

      # Set global Axis Labels
      g.set_axis_labels("Year", "Average Price (in USD/kWh)", fontweight='bold')


      # Add a Main Title above the subplots
      g.fig.suptitle(f'Evolution of Electricity Prices per sector in the state of {chosen_state}\n2001-2023',
                    fontweight='bold', fontsize=18)


      # Manual definition of icons:
      # 'C0' is the standard first color (Blue), 'C1' is the second (Orange)
      legend_elements = [
          Line2D([0], [0], color='C0', lw=2, marker='o', linestyle='-',
                label='Nominal Price'),
          Line2D([0], [0], color='C1', lw=2, marker='x', linestyle='--',
                label='Real Price (in 2023 US Dollars)')
      ]

      # Create the legend using the manual elements
      leg = g.fig.legend(handles=legend_elements,
                        title='Price Category',
                        loc='center right',
                        bbox_to_anchor=(1.12, 0.8), #position legend box
                        frameon=True,
                        shadow=False,
                        fontsize=11,
                        title_fontproperties={'weight': 'bold', 'size': 12},
                        labelspacing=1.5,   # This adds the vertical whitespace between rows
                        borderpad=1.5)      # This adds whitespace inside the box


      # Reduce 'right' to 0.80 to create a 20% "empty lane" on the right side
      plt.subplots_adjust(
            right=0.80,   # Squeezes the 4 plots to the left
            top=0.88,     # Moves plots down to give the Title room
            bottom=0.10,  # Gives the footnote room
            hspace=0.4,   # Vertical space between top and bottom boxes
            wspace=0.2    # Horizontal space between left and right boxes
      )

      #-------------------------
      # FINAL LAYOUT ADJUSTMENTS
      #-------------------------

      # Add Footnote at the bottom of the whole figure
      g.fig.text(0.05, -0.05,
                'Source:\nU.S. Electricity Prices dataset available on Kaggle [https://www.kaggle.com/datasets/alistairking/electricity-prices]\nReal Price adjusted for inflation/deflation using The Consumer Price Index for All Urban Consumers [https://fred.stlouisfed.org/series/CPIAUCSL]',
                color='gray', style='italic', fontsize=9)


      logger.info(f'\nINFO: The line graph for {chosen_state} was created successfully.\n')

      return g #return the FacetGrid object with all modifications

    except Exception as e:
      logger.info(f'An unexpected error occured during data visualisation of interannual trend: {e}.')
      raise



  def interseasonal_trend(self, 
                          chosen_state: str, 
                          chosen_sector: str
                          ):

    try:

      logger.info(f"Processing interseasonal heatmap for state {chosen_state} - {chosen_sector} sector...")

      # 1. Make copy of the sql_df
      sql_df = self.sql_df.copy()

      # 2. Filter the DataFrame for user-given state and sector using Pandas logic 
      mask = (sql_df['stateDescription'] == chosen_state) & \
             (sql_df['sectorName'] == chosen_sector)
      
      df_filtered = sql_df[mask]

      if df_filtered.empty:
              raise ValueError(f'No data found for: {chosen_state} and {chosen_sector}')

      # 3. Return the filtered result through __visualisation method
      return self.__visualisation_interseasonal_trend(df_filtered, chosen_state, chosen_sector)


    except Exception as e:
      logger.info(f'An unexpected error occured during state/sector filtering for interseasonal trend analysis: {e}.')
      raise

  def __visualisation_interseasonal_trend(self,
                      df: pd.DataFrame,
                      chosen_state: str,
                      chosen_sector: str):

    try:

      #---------------
      # Visualisation
      #---------------

      # Filter for a specific sector: residenntial, commerical, industrial or transportation
      df_heat = df[df['sectorName'] == chosen_sector].copy()

      # Prepare the data: Ensure we have Month names and Years
      # (first convert 'time' column to a datetime object)
      df_heat['time'] = pd.to_datetime(df_heat['year'].astype(str) + '-' + df_heat['month'].astype(str) + '-1')
      df_heat['Month'] = df_heat['time'].dt.strftime('%b') # Jan, Feb...
      df_heat['Year'] = df_heat['time'].dt.year

      # This order ensures the heatmap starts in January (not by alphabetical order)
      month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

      # Create the Pivot Table
      # Index = Vertical (Years), Columns = Horizontal (Months), Values = Price
      pivot_table = df_heat.pivot(index='Year', columns='Month', values='avg_real_price_per_kwh')
      pivot_table = pivot_table[month_order] # Reorder columns chronologically

      # Plot the Heatmap
      plt.figure(figsize=(14, 10))
      heatmap = sns.heatmap(pivot_table,
                annot=True,       # Show the actual price numbers in the boxes
                fmt=".2f",        # Round to 2 decimal places
                cmap="YlOrRd",    # Yellow-Orange-Red (darker = more expensive)
                linewidths=.5,    # Add small gaps between boxes
                cbar_kws={'label': 'Average Price (USD / kWh)'})
      
      # Make sure that years on y-axis are positioned horizontally
      plt.yticks(rotation=0) 

      # Assign the colorbar from the heatmap to variable cbar
      cbar = heatmap.collections[0].colorbar

      # Set the fontweight (and size if you want) manually
      cbar.set_label('Average Price (USD / kWh)', fontweight='bold', fontsize=11)

      # Define min and max year for heatmap title
      min_year = df_heat['Year'].min()
      max_year = df_heat['Year'].max()

      # Labels and Titles
      # The Main Title (Large size)
      # Suptitle (Super Title) for the top line
      plt.suptitle(f'Seasonal Variations in Electricity Prices: {chosen_sector.title()} sector in the state of {chosen_state}\n{min_year}-{max_year}',
                  fontsize=18,
                  fontweight='bold',
                  y=0.96, # 'y' moves it slightly up to make room for the subtitle
                  x= 0.44) # Shifted left to account for the colorbar

      # Subtitle
      # x=0.5 is exactly the middle of the figure
      # ha='center' ensures the text itself is centered on that 0.5 point
      plt.figtext(0.44, 0.88, 'Prices adjusted to 2023 US Dollars',
                  fontsize=11, style = 'italic', ha='center', color='black')

      plt.xlabel('Month', fontweight='bold')
      plt.ylabel('Year', fontweight='bold')

      #-------------------------
      # FINAL LAYOUT ADJUSTMENTS
      #-------------------------

      # Add Footnote at the bottom of the whole figure
      plt.figtext(0.05, 0.02,
                'Source:\nU.S. Electricity Prices dataset availaible on Kaggle [https://www.kaggle.com/datasets/alistairking/electricity-prices]\nReal Price adjusted for inflation/deflation using The Consumer Price Index for All Urban Consumers [https://fred.stlouisfed.org/series/CPIAUCSL]',
                color='gray', style='italic', fontsize=8)

      plt.tight_layout(rect=[0, 0.10, 0.95, 0.93])

      logger.info(f'\nINFO: The heatmap for {chosen_state} (sector: {chosen_sector}) was created successfully.\n')

      #Store hidden active canvas in variable current_heatmap
      current_heatmap = plt.gcf()
      return current_heatmap

    except Exception as e:
       logger.info(f'An unexpected error occured during data visualisation of interseasonal trend: {e}.')
       raise



  def state_ranking(self, 
                    chosen_year: int,
                    chosen_sector: str
                    ):

    try:

      logger.info(f"Processing state ranking barchart for {chosen_sector} sector ({chosen_year})...")

      # 1. Use the pre-calculated data from your SQL View
      df = self.sql_df.copy()

      # 2. Filter for the specific sector (Case-insensitive)
      # Since SQL data is clean, we just filter for the rows we need
      df_sector = df[df['sectorName'] == chosen_sector]

      # 3. Identify the most recent year in the dataset (this is a fixed year, it does not change)
      year_2023 = df['year'].max()

      # 4. Extract average real prices per state for the two years
      price_choice = df_sector[df_sector['year'] == chosen_year].groupby('stateDescription')['avg_real_price_per_kwh'].mean()
      price_2023 = df_sector[df_sector['year'] == year_2023].groupby('stateDescription')['avg_real_price_per_kwh'].mean()

      # 5. Combine into a Summary DataFrame
      summary = pd.DataFrame({
          f'{price_choice}_Price': price_choice,
          '2023_Price': price_2023
      }).dropna() # Drop states that don't exist in both years

      # 6. Calculate % Change
      summary['pct_change'] = ((summary['2023_Price'] - summary[f'{price_choice}_Price']) / summary[f'{price_choice}_Price']) * 100
      summary = summary.sort_values('pct_change', ascending=False)

      # 7. Prepare visualization helpers
      summary['color_group'] = ['Positive' if x >= 0 else 'Negative' for x in summary['pct_change']]
      color_map = {'Positive': '#0072B2', 'Negative': '#E69F00'}

      if summary.empty:
          raise ValueError(f'No data found for: {chosen_year} and {chosen_sector}')

      # 8. Return the results of summary dataframe together with color_map dictionary and chosen_year, chosen_sector through __visualisation method
      return self.__visualisation_state_ranking(summary, color_map, chosen_year, chosen_sector)


    except Exception as e:
      logger.info(f'An unexpected error occured during the processing of state ranking: {e}.')
      raise

  def __visualisation_state_ranking(self,
                      summary: pd.DataFrame,
                      color_map: dict,
                      chosen_year: int,
                      chosen_sector: str):

    try:

      #---------------
      # Visualisation
      #---------------

      # Reset the index so 'stateDescription' becomes a column
      plot_df = summary.reset_index()

      # Set the figure size (Height should be large to fit all 50 states)
      plt.figure(figsize=(10, 12))

      # Add the horizontal grid FIRST or set zorder to 0
      plt.grid(axis='y', linestyle=':', alpha=0.5, color='gray', zorder=0)

      # Create the Horizontal Bar Chart and assign it to variable ax
      ax = sns.barplot(
          data=plot_df,
          x='pct_change',
          y='stateDescription',
          hue = 'color_group',
          palette = color_map,
          legend= False,
          zorder = 3
          )


      for p in ax.patches:
        width = p.get_width()
        if width == 0:
          continue # Skip the 0 line

      # Add a '+' sign if the number is positive, negative numbers handle their own '-' sign
        label = f"{'+' if width >= 0 else ''}{width:.1f}%"

        # Calculate position: x is the tip of the bar, y is the center height
        ax.annotate(label,
                    (width, p.get_y() + p.get_height() / 2),
                    xytext=(5 if width > 0 else -5, 0),
                    textcoords='offset points',
                    ha='left' if width > 0 else 'right',
                    va='center',
                    fontsize=8)

      # Calculate the current range of the data
      xmin = plot_df['pct_change'].min()
      xmax = plot_df['pct_change'].max()
      data_range = xmax - xmin

      # Define a margin (e.g., 15% of the total range)
      # This ensures that whether the max is 5% or 60%, the label always fits
      margin = data_range * 0.15

      # Apply the dynamic limits
      ax.set_xlim(xmin - margin, xmax + margin)

      # Add a vertical line at 0% for visual reference
      plt.axvline(0, color='black', lw=1, ls='--')

      # Add the zero line (highly recommended for this type of chart)
      plt.axvline(0, color='black', lw=1.5, ls='--')

      # Labels and Titles
      # Main Title (suptitle())
      plt.suptitle(f'Change in Average Electricity Price for {chosen_sector.title()} sector\n{chosen_year} vs. 2023',
                fontweight='bold', fontsize=16, y= 0.96)


      #Sub Title
      # 2. Subtitle (The 2023 USD note)
      # y=0.94 places it right under the main title
      plt.figtext(0.5, 0.90, 'Prices adjusted to 2023 US Dollars',
            fontsize=12,
                  ha='center',
                  style= 'italic',
                  color='black')

      plt.xlabel('Real Price Change (%)', fontweight='bold')
      plt.ylabel('State', fontweight='bold')

      # Add Grid for easier reading
      plt.grid(axis='x', linestyle=':', alpha=0.7)

      # Add light horizontal lines for each state
      plt.grid(axis='y', linestyle='--', alpha=0.1, color='gray')

      # Optional: add a light vertical grid too for the numbers
      plt.grid(axis='x', linestyle='--', alpha=0.3, zorder=0)

      #-------------------------
      # FINAL LAYOUT ADJUSTMENTS
      #-------------------------

      # Add Footnote at the bottom of the whole figure
      plt.figtext(0.05, 0.02,
                'Source:\nU.S. Electricity Prices dataset availaible on Kaggle [https://www.kaggle.com/datasets/alistairking/electricity-prices]\nReal Price adjusted for inflation/deflation using The Consumer Price Index for All Urban Consumers [https://fred.stlouisfed.org/series/CPIAUCSL]',
                color='gray', style='italic', fontsize=8)

      plt.tight_layout(rect=[0, 0.10, 0.95, 0.93])

      logger.info(f'\nINFO: The barchart for {chosen_sector} ({chosen_year}) was created successfully.\n')

    #Store hidden active canvas in variable current_barchart
      current_barchart = plt.gcf()
      return current_barchart
    

    except Exception as e:
      logger.info(f'An unexpected error occured during the visualisation of state ranking: {e}.')
      raise



if __name__ == '__main__':

  #test data  
  state_selection = ['Hawaii', 'Texas', 'Louisiana', 'Washington']
  sector_selection = ['residential', 'commercial', 'industrial', 'transportation']
  year_selection = [2002, 2007, 2016, 2022]

  sql_df = get_azure_sql_data()

  analyzer = ElectricityPriceAnalyzer(sql_df=sql_df)

  for i in range(len(state_selection)):

    analyzer.interannual_trend(chosen_state= state_selection[i])
    analyzer.interseasonal_trend(chosen_state= state_selection[i], chosen_sector = sector_selection[i])
    analyzer.state_ranking(chosen_year = year_selection[i], chosen_sector = sector_selection[i])