import os
import numpy as np
import pandas as pd
import matplotlib
# Use non-interactive backend for tests and headless environments
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from matplotlib.colors import Normalize
from matplotlib import cm


class CancellationVisualizer:
    """Minimal CancellationVisualizer suitable for tests and as a drop-in.

    Expects a pandas DataFrame with columns: origin, dest, cancelled, weather_delay, month
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def plot_route_network(self, save_path='outputs/route_network.png'):
        os.makedirs(os.path.dirname(save_path) or '.', exist_ok=True)
        df = self.df.copy()

        # Create a blank visualization if no data or missing required columns
        if df.empty or not all(col in df.columns for col in ['origin', 'dest', 'cancelled']):
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, 'No flight data available', 
                horizontalalignment='center', verticalalignment='center')
            plt.savefig(save_path)
            plt.close()
            return

        # Aggregate per route
        route = df.groupby(['origin', 'dest']).agg(
            flights=('cancelled', 'count'),
            cancel_rate=('cancelled', 'mean')
        ).reset_index()

        # Node sizes (total flights per airport)
        node_counts = pd.concat([
            route.groupby('origin')['flights'].sum(),
            route.groupby('dest')['flights'].sum()
        ]).groupby(level=0).sum()

        G = nx.Graph()
        for node, cnt in node_counts.items():
            G.add_node(node, flights=int(cnt))

        # Add edges with cancellation rate
        for _, r in route.iterrows():
            o, d = r['origin'], r['dest']
            # If self-edge, skip
            if o == d:
                continue
            G.add_edge(o, d, weight=int(r['flights']), cancel_rate=float(r['cancel_rate']))

        plt.figure(figsize=(10, 8))
        # Use spring layout for clarity in tests
        pos = nx.spring_layout(G, seed=42, k=0.7)

        if len(G) == 0:
            # Create empty placeholder
            plt.text(0.5, 0.5, 'No route data', ha='center')
            plt.axis('off')
            plt.savefig(save_path)
            plt.close()
            return

        sizes = np.array([G.nodes[n]['flights'] for n in G.nodes()])
        sizes_scaled = 300 * (sizes / sizes.max())

        edge_cancel = np.array([G[u][v]['cancel_rate'] for u, v in G.edges()])
        cmap = plt.colormaps['RdYlGn_r']  # Use new API
        norm = Normalize(vmin=edge_cancel.min() if len(edge_cancel) else 0, vmax=edge_cancel.max() if len(edge_cancel) else 1)
        edge_colors = cmap(norm(edge_cancel))

        nx.draw_networkx_nodes(G, pos, node_size=sizes_scaled, node_color='lightblue', linewidths=0.5)
        edges = nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=2, alpha=0.9)
        nx.draw_networkx_labels(G, pos, font_size=8)

        sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
        sm.set_array([])
        # Create an axis for the colorbar
        cax = plt.gcf().add_axes([0.92, 0.2, 0.02, 0.6])
        plt.colorbar(sm, cax=cax).set_label('Route cancellation rate')

        plt.title('Route Network — Edge color: cancellation rate; Node size: number of flights')
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(save_path, dpi=120)
        plt.close()

    def plot_seasonal_patterns(self, save_path='outputs/seasonal_patterns.png'):
        os.makedirs(os.path.dirname(save_path) or '.', exist_ok=True)
        df = self.df.copy()

        # Create a blank visualization if no data or missing required columns
        if df.empty or not all(col in df.columns for col in ['month', 'cancelled']):
            plt.figure(figsize=(12, 9))
            plt.text(0.5, 0.5, 'No seasonal data available', 
                horizontalalignment='center', verticalalignment='center')
            plt.savefig(save_path)
            plt.close()
            return

        # Ensure month integer column
        try:
            df['month'] = df['month'].astype(int)
        except Exception:
            df['month'] = pd.to_datetime(df['month']).dt.month

        seasons = {
            'Winter': [12, 1, 2],
            'Spring': [3, 4, 5],
            'Summer': [6, 7, 8],
            'Fall':   [9, 10, 11],
        }

        plt.figure(figsize=(12, 9))
        for i, (season_name, months) in enumerate(seasons.items(), start=1):
            ax = plt.subplot(2, 2, i)
            s_df = df[df['month'].isin(months)].copy()
            if s_df.empty:
                ax.text(0.5, 0.5, 'No data', ha='center')
                ax.set_title(season_name)
                continue
            s_df['month_label'] = s_df['month'].apply(lambda m: pd.to_datetime(str(m), format='%m').strftime('%b'))
            sns.boxplot(x='month_label', y='cancelled', data=s_df, ax=ax)
            ax.set_ylim(-0.05, 1.05)
            ax.set_title(season_name)
            ax.set_ylabel('Cancelled (0/1)')
            ax.set_xlabel('Month')

        plt.tight_layout()
        plt.suptitle('Cancellation distribution by season (boxplots)', y=1.02)
        plt.savefig(save_path, dpi=120, bbox_inches='tight')
        plt.close()

    def plot_weather_impact(self, save_path='outputs/weather_impact.png'):
        os.makedirs(os.path.dirname(save_path) or '.', exist_ok=True)
        df = self.df.copy()

        # Create a blank visualization if no data or missing required columns
        if df.empty or not all(col in df.columns for col in ['weather_delay', 'cancelled', 'month']):
            plt.figure()
            plt.text(0.5, 0.5, 'No weather impact data available', ha='center')
            plt.axis('off')
            plt.savefig(save_path)
            plt.close()
            return

        # Drop rows with missing values in required columns
        df = df.dropna(subset=['weather_delay', 'cancelled', 'month'])
        if df.empty:
            plt.figure()
            plt.text(0.5, 0.5, 'No data (all values are null)', ha='center')
            plt.axis('off')
            plt.savefig(save_path)
            plt.close()
            return

        try:
            df['month'] = df['month'].astype(int)
        except Exception:
            df['month'] = pd.to_datetime(df['month']).dt.month

        plt.figure(figsize=(9, 7))
        jitter = (np.random.rand(len(df)) - 0.5) * 0.02
        sc = plt.scatter(df['weather_delay'], df['cancelled'] + jitter, c=df['month'], cmap='tab10', alpha=0.6, s=25)

        bins = np.linspace(df['weather_delay'].min(), df['weather_delay'].max(), 25)
        df['wd_bin'] = pd.cut(df['weather_delay'], bins, include_lowest=True)
        bin_stats = df.groupby('wd_bin').agg(
            weather_delay_mean=('weather_delay', 'mean'),
            cancel_prob=('cancelled', 'mean'),
            count=('cancelled', 'count')
        ).dropna()

        if len(bin_stats) >= 2:
            coeffs = np.polyfit(bin_stats['weather_delay_mean'], bin_stats['cancel_prob'], 1)
            x = np.linspace(df['weather_delay'].min(), df['weather_delay'].max(), 200)
            y = np.polyval(coeffs, x)
            plt.plot(x, y, color='black', linewidth=2, label=f'Linear fit (slope={coeffs[0]:.3f})')

        cbar = plt.colorbar(sc)
        cbar.set_label('Month')
        plt.xlabel('Weather delay (minutes)')
        plt.ylabel('Cancellation (0/1)')
        plt.title('Weather delay vs cancellation probability')

        wd_thresh = df['weather_delay'].quantile(0.95)
        outliers = df[(df['weather_delay'] >= wd_thresh) & (df['cancelled'] == 1)]
        for _, row in outliers.iterrows():
            plt.annotate(f"{row.get('origin','')}-{row.get('dest','')}\n{int(row['weather_delay'])}m",
                         xy=(row['weather_delay'], row['cancelled']), xytext=(5, 5), textcoords='offset points', fontsize=7)

        plt.legend()
        plt.tight_layout()
        plt.savefig(save_path, dpi=120)
        plt.close()

    def generate_all_visualizations(self):
        os.makedirs('outputs', exist_ok=True)
        self.plot_route_network(save_path='outputs/route_network.png')
        self.plot_seasonal_patterns(save_path='outputs/seasonal_patterns.png')
        self.plot_weather_impact(save_path='outputs/weather_impact.png')


if __name__ == '__main__':
    # Example: Load your data from a CSV file
    # Replace 'your_data.csv' with your actual data file path
    try:
        # Try to load user's data file
        df = pd.read_csv('your_data.csv')
        
        # If your columns have different names, rename them
        # Example:
        # df = df.rename(columns={
        #     'Origin_Airport': 'origin',
        #     'Destination_Airport': 'dest',
        #     'Is_Cancelled': 'cancelled',
        #     'Weather_Delay_Minutes': 'weather_delay',
        #     'Month_of_Flight': 'month'
        # })
        
        print("Found and loaded your_data.csv")
        
    except FileNotFoundError:
        print("Demo mode: Creating synthetic data")
        # Fall back to demo data if no file found
        data = {
            'origin': ['A', 'A', 'B', 'B', 'C', 'C', 'D', 'D'] * 8,
            'dest':   ['B', 'C', 'A', 'D', 'A', 'D', 'A', 'B'] * 8,
            'cancelled': np.random.binomial(1, 0.1, 64),
            'weather_delay': np.random.exponential(10, 64),
            'month': np.random.randint(1, 13, 64)
        }
        df = pd.DataFrame(data)
    
    # Create visualizer and generate all plots
    viz = CancellationVisualizer(df)
    viz.generate_all_visualizations()
    
    print("\nVisualizations created in outputs/:")
    print("- outputs/route_network.png")
    print("- outputs/seasonal_patterns.png")
    print("- outputs/weather_impact.png")
