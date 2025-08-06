import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

# System Overview
def create_system_overview():
    plt.figure(figsize=(12, 8))
    G = nx.DiGraph()
    nodes = [
        "Neural Activity", "Ogle-Glass", "Predictions",
        "AI Enhancement", "Value Creation", "Superliquidity",
        "Development Funds", "Space", "Microworlds", "Safety"
    ]
    G.add_nodes_from(nodes)
    edges = [
        ("Neural Activity", "Ogle-Glass"),
        ("Ogle-Glass", "Predictions"),
        ("Predictions", "AI Enhancement"),
        ("AI Enhancement", "Value Creation"),
        ("Value Creation", "Superliquidity"),
        ("Superliquidity", "Development Funds"),
        ("Development Funds", "Space"),
        ("Development Funds", "Microworlds"),
        ("Development Funds", "Safety")
    ]
    G.add_edges_from(edges)
    pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color='lightblue', 
            node_size=2000, font_size=10, font_weight='bold')
    plt.savefig('illustrations/01_system_overview.png')
    plt.close()

# Value Creation
def create_value_pie():
    plt.figure(figsize=(10, 8))
    sizes = [45, 25, 20, 10]
    labels = ['Neural Predictions', 'Data Capitalization',
              'Energy Efficiency', 'Network Effects']
    colors = ['#ff9999', '#99ff99', '#9999ff', '#ffff99']
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%')
    plt.title('Value Creation Components')
    plt.savefig('illustrations/02_value_creation.png')
    plt.close()

# Growth Projection
def create_growth_projection():
    plt.figure(figsize=(12, 6))
    years = [1, 3, 5]
    values = [57.9, 579, 5790]
    plt.plot(years, values, 'bo-', linewidth=2, markersize=10)
    plt.yscale('log')
    plt.xlabel('Years')
    plt.ylabel('Value (Billion $)')
    plt.title('Growth Projection')
    plt.grid(True)
    plt.savefig('illustrations/03_growth_projection.png')
    plt.close()

# Fund Allocation
def create_fund_allocation():
    plt.figure(figsize=(10, 6))
    categories = ['Space', 'Simulation', 'Safety']
    space = [30, 25, 25, 20]
    simulation = [35, 35, 30]
    safety = [40, 30, 30]
    
    x = np.arange(len(categories))
    width = 0.35
    
    plt.bar(x - width/2, [space[0], simulation[0], safety[0]], width, label='Research')
    plt.bar(x + width/2, [space[1], simulation[1], safety[1]], width, label='Development')
    
    plt.xlabel('Fund Categories')
    plt.ylabel('Allocation (%)')
    plt.title('Fund Allocation')
    plt.xticks(x, categories)
    plt.legend()
    plt.savefig('illustrations/04_fund_allocation.png')
    plt.close()

if __name__ == "__main__":
    create_system_overview()
    create_value_pie()
    create_growth_projection()
    create_fund_allocation()