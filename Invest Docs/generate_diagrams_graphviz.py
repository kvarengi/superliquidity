from graphviz import Digraph

# System Overview
def create_system_overview():
    dot = Digraph(comment='System Overview')
    dot.attr(rankdir='TB')
    
    # Add nodes
    dot.node('NA', 'Neural Activity')
    dot.node('OG', 'Ogle-Glass')
    dot.node('PR', 'Predictions')
    dot.node('AI', 'AI Enhancement')
    dot.node('VC', 'Value Creation')
    dot.node('SL', 'Superliquidity')
    dot.node('DF', 'Development Funds')
    dot.node('SP', 'Space')
    dot.node('MW', 'Microworlds')
    dot.node('SF', 'Safety')
    
    # Add edges
    dot.edge('NA', 'OG')
    dot.edge('OG', 'PR')
    dot.edge('PR', 'AI')
    dot.edge('AI', 'VC')
    dot.edge('VC', 'SL')
    dot.edge('SL', 'DF')
    dot.edge('DF', 'SP')
    dot.edge('DF', 'MW')
    dot.edge('DF', 'SF')
    
    dot.render('illustrations/01_system_overview', format='png', cleanup=True)

# Value Flow
def create_value_flow():
    dot = Digraph(comment='Value Flow')
    dot.attr(rankdir='LR')
    
    with dot.subgraph(name='cluster_0') as c:
        c.attr(label='User Layer')
        c.node('U1', 'Neural Input')
        c.node('U2', 'Predictions')
    
    with dot.subgraph(name='cluster_1') as c:
        c.attr(label='Processing')
        c.node('P1', 'AI Enhancement')
        c.node('P2', 'Value Multiplication')
    
    with dot.subgraph(name='cluster_2') as c:
        c.attr(label='Market')
        c.node('M1', 'Superliquidity')
        c.node('M2', 'Instant Trading')
    
    dot.edge('U1', 'U2')
    dot.edge('U2', 'P1')
    dot.edge('P1', 'P2')
    dot.edge('P2', 'M1')
    dot.edge('M1', 'M2')
    
    dot.render('illustrations/02_value_flow', format='png', cleanup=True)

# Fund Structure
def create_fund_structure():
    dot = Digraph(comment='Fund Structure')
    dot.attr(rankdir='TB')
    
    with dot.subgraph(name='cluster_0') as c:
        c.attr(label='Development Funds')
        c.node('F1', 'Space Exploration\n30%')
        c.node('F2', 'Microworld Simulation\n30%')
        c.node('F3', 'Safety Systems\n40%')
    
    with dot.subgraph(name='cluster_1') as c:
        c.attr(label='Applications')
        c.node('A1', 'Research')
        c.node('A2', 'Infrastructure')
        c.node('A3', 'Operations')
    
    dot.edge('F1', 'A1')
    dot.edge('F1', 'A2')
    dot.edge('F2', 'A2')
    dot.edge('F2', 'A3')
    dot.edge('F3', 'A1')
    dot.edge('F3', 'A3')
    
    dot.render('illustrations/03_fund_structure', format='png', cleanup=True)

# Growth Model
def create_growth_model():
    dot = Digraph(comment='Growth Model')
    dot.attr(rankdir='TB')
    
    with dot.subgraph(name='cluster_0') as c:
        c.attr(label='Year 1')
        c.node('Y1U', '1M Users')
        c.node('Y1V', '$57.9B Value')
    
    with dot.subgraph(name='cluster_1') as c:
        c.attr(label='Year 3')
        c.node('Y3U', '10M Users')
        c.node('Y3V', '$579B Value')
    
    with dot.subgraph(name='cluster_2') as c:
        c.attr(label='Year 5')
        c.node('Y5U', '100M Users')
        c.node('Y5V', '$5.79T Value')
    
    dot.edge('Y1U', 'Y1V')
    dot.edge('Y1V', 'Y3U')
    dot.edge('Y3U', 'Y3V')
    dot.edge('Y3V', 'Y5U')
    dot.edge('Y5U', 'Y5V')
    
    dot.render('illustrations/04_growth_model', format='png', cleanup=True)

if __name__ == "__main__":
    create_system_overview()
    create_value_flow()
    create_fund_structure()
    create_growth_model()