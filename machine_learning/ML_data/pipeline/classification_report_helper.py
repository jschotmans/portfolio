import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def save_classification_report(reports_to_save):
    """HELPER FUNCTION TO SAVE CLASSIFICATION REPORT OF THE SELECTED MODEL"""

    try:

        for report in reports_to_save:
                # Convert the dictionary report to a DataFrame for pretty plotting
                df = pd.DataFrame(report["data"]).transpose().round(4)
                
                # Create a Matplotlib figure
                fig, ax = plt.subplots(figsize=(10, 3))
                ax.axis('off') # Hide axes
                ax.set_title(report["title"], fontweight="bold", size=14, pad=5)

                # Create the table
                table = ax.table(
                    cellText=df.values, 
                    colLabels=df.columns, 
                    rowLabels=df.index, 
                    loc='center', 
                    cellLoc='center'
                )
                table.auto_set_font_size(False)
                table.set_fontsize(11)
                table.scale(1.2, 1.5)

                # Save to the output folder 
                output_dir = Path(__file__).resolve().parent.parent.parent / "output"
                output_dir.mkdir(parents=True, exist_ok=True)
                output_file = output_dir / f'{report["filename"]}'
                plt.savefig(output_file, bbox_inches='tight', dpi=300)
                plt.close(fig) 

    except Exception as e:
         raise Exception(f"An error occured in save classification report function: {e}.")
