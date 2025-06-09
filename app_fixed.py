# --- 1. IMPORTS ---
import os
import json
import pandas as pd
from tqdm import tqdm
import dash
from dash import dcc, html, dash_table, callback_context
from dash.dependencies import Input, Output, State
import plotly.express as px
import plotly.graph_objects as go
import functools
import re

print("✅ Libraries imported successfully.")

# --- COLOR SCHEME DEFINITION ---
# Define a consistent color palette for countries
COLOR_PALETTE = px.colors.qualitative.Dark24 + px.colors.qualitative.Light24
# Create a function to assign consistent colors to countries
def get_country_color_map(countries):
    """Assign consistent colors to countries"""
    unique_countries = sorted(list(set(countries)))
    color_map = {}
    for i, country in enumerate(unique_countries):
        color_map[country] = COLOR_PALETTE[i % len(COLOR_PALETTE)]
    return color_map

# --- 2. DATA LOADING & PROCESSING ---

# --- IMPORTANT: CONFIGURE YOUR BASE DIRECTORY ---
# The app can load data from two possible locations:
# 1. Main international police data: ../../scraped_Google Search_metadata
#    Contains: 79 UK agencies + 44 international agencies from 20+ countries
#    Countries include: UK, USA, Canada, Australia, Germany, France, Italy, 
#    Netherlands, Belgium, Denmark, Finland, Argentina, Brazil, Chile, Colombia,
#    Mexico, China, Japan, South Korea, Hong Kong, Singapore, Israel, Kenya, 
#    Nigeria, South Africa, and more!
# 2. Additional scraped data: ../scraped_Google Search_metadata
#    Contains: Additional US city police departments

# Option 1: Main international police data (default)
MAIN_SCRAPED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'scraped_Google Search_metadata'))

# Option 2: Additional scraped data in Police websites folder
ADDITIONAL_SCRAPED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scraped_Google Search_metadata'))

# CHANGE THIS to switch between data sources
METADATA_DIR = MAIN_SCRAPED_DIR  # Use MAIN_SCRAPED_DIR for international data, ADDITIONAL_SCRAPED_DIR for additional data

print(f"📁 Using data directory: {METADATA_DIR}")

# Function to clean agency name by removing query terms
def clean_agency_name(filename):
    """Remove query terms and clean up agency name"""
    # Remove file extension
    name = filename.replace('.jsonl', '')
    
    # Remove common query patterns
    patterns = [
        r'_strategy_OR_strategic',
        r'_strategi[a-z]*_OR_strategi[a-z]*',
        r'_estrat[a-z]*_OR_estrat[a-z]*',
        r'_stratégie_OR_stratégique',
        r'_Strategie_OR_strategisch',
        r'_strategia_OR_strategico',
        r'_אסטרטגיה_OR_אסטרטגי',
        r'_전략_OR_전략적',
        r'_策략_OR_策略性',
        r'_strateji_OR_stratejik'
    ]
    
    import re
    for pattern in patterns:
        name = re.sub(pattern, '', name)
    
    # Replace underscores with dots for domains
    # but preserve underscores that are part of the domain structure
    parts = name.split('_')
    if len(parts) > 2 and parts[0] in ['www', 'https']:
        # It's a domain like www_police_gov_au
        name = '.'.join(parts)
    else:
        # Replace underscores with spaces for better readability
        name = name.replace('_', ' ')
    
    return name

# Function to extract country from filename
def extract_country(filename):
    """Extract country from filename based on domain patterns"""
    filename_lower = filename.lower()
    
    # Direct country mappings based on domain patterns
    if '_police_uk_' in filename:
        return 'United Kingdom'
    elif 'poliisi_fi' in filename:
        return 'Finland'
    elif 'politi_dk' in filename:
        return 'Denmark'
    elif '.ca_' in filename or 'gc_ca' in filename:
        return 'Canada'
    elif '_gov_au' in filename or '.au_' in filename:
        return 'Australia'
    elif '_gob_ar' in filename or '.ar_' in filename:
        return 'Argentina'
    elif '.de_' in filename or '_de_' in filename:
        return 'Germany'
    elif '.cl_' in filename or '_cl_' in filename:
        return 'Chile'
    elif '.cn_' in filename or '_cn_' in filename:
        return 'China'
    elif '_gob_mx' in filename or '.mx_' in filename:
        return 'Mexico'
    elif '.ke_' in filename or '_ke_' in filename:
        return 'Kenya'
    elif '.jp_' in filename or '_jp_' in filename:
        return 'Japan'
    elif '.ng_' in filename or '_ng_' in filename:
        return 'Nigeria'
    elif '.br_' in filename or '_br_' in filename:
        return 'Brazil'
    elif 'gouv_fr' in filename or '.fr_' in filename:
        return 'France'
    elif '.kr_' in filename or '_kr_' in filename:
        return 'South Korea'
    elif '.hk_' in filename or '_hk_' in filename:
        return 'Hong Kong'
    elif '.il_' in filename or '_il_' in filename:
        return 'Israel'
    elif '.sg_' in filename or '_sg_' in filename:
        return 'Singapore'
    elif '.co_' in filename or '_co_' in filename:
        return 'Colombia'
    elif '.be_' in filename or '_be_' in filename:
        return 'Belgium'
    elif '.nl_' in filename or '_nl_' in filename:
        return 'Netherlands'
    elif '.it_' in filename or '_it_' in filename:
        return 'Italy'
    elif '.za_' in filename or '_za_' in filename:
        return 'South Africa'
    elif '_gov' in filename or '.gov' in filename:
        return 'United States'
    else:
        return 'Other'

# Use a cache to prevent re-loading data every time a user interacts.
# The app will only re-scan the files when it is first launched.
@functools.lru_cache(maxsize=None)
def load_analysis_data(data_directory):
    """
    Scans the data directory, processes .jsonl files, and returns a
    pandas DataFrame with the analysis.
    """
    print(f"--- Scanning for data in: {data_directory} ---")
    
    # First check if we have a summary file (for deployment)
    summary_file = os.path.join(os.path.dirname(__file__), 'police_data_summary.json')
    if os.path.exists(summary_file):
        print(f"📁 Loading from summary file: {summary_file}")
        df = pd.read_json(summary_file)
        print(f"✅ Loaded {len(df)} agencies from summary")
        return df
    
    # Otherwise process JSONL files
    analysis_data = []
    
    if not os.path.isdir(data_directory):
        print(f"❌ ERROR: Data directory not found at {data_directory}")
        return pd.DataFrame(columns=['source', 'country', 'rows', 'attachments'])

    try:
        source_files = [f for f in os.listdir(data_directory) if f.endswith('.jsonl')]
        if not source_files:
            print("❌ No .jsonl files found.")
            return pd.DataFrame(columns=['source', 'country', 'rows', 'attachments'])
    except FileNotFoundError:
        print(f"❌ ERROR: Cannot access directory contents. Check permissions and path.")
        return pd.DataFrame(columns=['source', 'country', 'rows', 'attachments'])

    for filename in tqdm(source_files, desc="Analyzing source files"):
        row_count = 0
        attachment_count = 0
        source_name = clean_agency_name(filename)
        country = extract_country(filename)
        file_path = os.path.join(data_directory, filename)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    row_count += 1
                    try:
                        data = json.loads(line)
                        attachment_count += len(data.get('attachments', []))
                    except json.JSONDecodeError:
                        continue
            
            analysis_data.append({
                'source': source_name,
                'country': country,
                'rows': row_count,
                'attachments': attachment_count,
                'filename': filename
            })
        except Exception as e:
            print(f"Error processing file {filename}: {e}")

    print("✅ Data aggregation complete.")
    return pd.DataFrame(analysis_data)

# --- 3. INITIALIZE THE DASH APP ---

# Load the data when the app starts
df = load_analysis_data(METADATA_DIR)

# Initialize the Dash application
app = dash.Dash(__name__, suppress_callback_exceptions=True)

# This line is needed for Heroku deployment
server = app.server

# --- 4. APP LAYOUT ---
app.layout = html.Div(style={'fontFamily': 'Arial, sans-serif', 'padding': '20px'}, children=[
    html.H1(
        children='International Police Strategy Documents Analysis',
        style={'textAlign': 'center', 'color': '#333'}
    ),
    html.P(
        children='Interactive dashboard showing search results and downloaded attachments containing "strategy" keywords from 120+ law enforcement agencies across 20+ countries.',
        style={'textAlign': 'center', 'color': '#666', 'maxWidth': '800px', 'margin': 'auto'}
    ),
    html.Hr(style={'margin': '20px 0'}),
    
    dcc.Tabs(id='main-tabs', value='per-country', children=[
        dcc.Tab(label='Per Country', value='per-country'),
        dcc.Tab(label='Top 20 Agencies', value='top-20'),
        dcc.Tab(label='All Agencies', value='all-agencies'),
        dcc.Tab(label='Data Table', value='data-table'),
    ]),
    
    html.Div(id='tab-content', style={'marginTop': '20px'})
])

# --- 5. HELPER FUNCTIONS FOR RENDERING TABS ---

def render_per_country_tab():
    # Aggregate data by country
    country_agg = df.groupby('country').agg({
        'source': 'count',
        'rows': 'sum',
        'attachments': 'sum'
    }).reset_index()
    country_agg.columns = ['Country', 'Number of Agencies', 'Total Search Results', 'Total Attachments']
    country_agg = country_agg.sort_values('Total Search Results', ascending=False)
    
    # Get color map for consistent colors across all charts
    color_map = get_country_color_map(country_agg['Country'].tolist())
    
    # Calculate appropriate height for bar charts based on number of countries
    bar_height = max(600, len(country_agg) * 35)
    
    # Create three visualizations
    return html.Div([
        html.H3('Country-Level Statistics', style={'textAlign': 'center', 'marginBottom': '30px'}),
        
        # Summary cards
        html.Div([
            html.Div([
                html.H4(f"{len(country_agg)}", style={'fontSize': '36px', 'margin': '0', 'color': '#4c72b0'}),
                html.P("Countries", style={'margin': '0', 'color': '#666'})
            ], style={'textAlign': 'center', 'flex': '1'}),
            html.Div([
                html.H4(f"{country_agg['Number of Agencies'].sum()}", style={'fontSize': '36px', 'margin': '0', 'color': '#4c72b0'}),
                html.P("Total Agencies", style={'margin': '0', 'color': '#666'})
            ], style={'textAlign': 'center', 'flex': '1'}),
            html.Div([
                html.H4(f"{country_agg['Total Search Results'].sum():,}", style={'fontSize': '36px', 'margin': '0', 'color': '#4c72b0'}),
                html.P("Total Search Results", style={'margin': '0', 'color': '#666'})
            ], style={'textAlign': 'center', 'flex': '1'}),
            html.Div([
                html.H4(f"{country_agg['Total Attachments'].sum():,}", style={'fontSize': '36px', 'margin': '0', 'color': '#4c72b0'}),
                html.P("Total Attachments", style={'margin': '0', 'color': '#666'})
            ], style={'textAlign': 'center', 'flex': '1'}),
        ], style={'display': 'flex', 'marginBottom': '40px', 'gap': '20px'}),
        
        # Charts in a 2x2 grid
        html.Div([
            # Agencies per country
            html.Div([
                dcc.Graph(
                    figure=px.bar(
                        country_agg, 
                        x='Number of Agencies', 
                        y='Country',
                        orientation='h',
                        title='Number of Police Agencies per Country (ALL Countries)',
                        labels={'Number of Agencies': 'Number of Agencies'},
                        color='Country',
                        color_discrete_map=color_map,
                        height=bar_height
                    ).update_layout(
                        yaxis={'categoryorder': 'total ascending'},
                        hovermode='y unified',
                        hoverlabel=dict(bgcolor="white", font_size=12),
                        showlegend=False,
                        margin=dict(l=150, r=20, t=50, b=50)
                    ).update_traces(
                        hovertemplate='<b>%{y}</b><br>%{x} agencies<extra></extra>'
                    )
                )
            ], style={'width': '48%', 'display': 'inline-block', 'marginRight': '2%'}),
            
            # Search results per country
            html.Div([
                dcc.Graph(
                    figure=px.bar(
                        country_agg, 
                        x='Total Search Results', 
                        y='Country',
                        orientation='h',
                        title='Total Search Results per Country (ALL Countries)',
                        labels={'Total Search Results': 'Search Results'},
                        color='Country',
                        color_discrete_map=color_map,
                        height=bar_height
                    ).update_layout(
                        yaxis={'categoryorder': 'total ascending'},
                        hovermode='y unified',
                        hoverlabel=dict(bgcolor="white", font_size=12),
                        showlegend=False,
                        margin=dict(l=150, r=20, t=50, b=50)
                    ).update_traces(
                        hovertemplate='<b>%{y}</b><br>%{x:,} search results<extra></extra>'
                    )
                )
            ], style={'width': '48%', 'display': 'inline-block', 'marginLeft': '2%'}),
        ]),
        
        html.Div([
            # Attachments per country
            html.Div([
                dcc.Graph(
                    figure=px.bar(
                        country_agg, 
                        x='Total Attachments', 
                        y='Country',
                        orientation='h',
                        title='Total Downloaded Attachments per Country (ALL Countries)',
                        labels={'Total Attachments': 'Attachments'},
                        color='Country',
                        color_discrete_map=color_map,
                        height=bar_height
                    ).update_layout(
                        yaxis={'categoryorder': 'total ascending'},
                        hovermode='y unified',
                        hoverlabel=dict(bgcolor="white", font_size=12),
                        showlegend=False,
                        margin=dict(l=150, r=20, t=50, b=50)
                    ).update_traces(
                        hovertemplate='<b>%{y}</b><br>%{x:,} attachments<extra></extra>'
                    )
                )
            ], style={'width': '48%', 'display': 'inline-block', 'marginRight': '2%'}),
            
            # Combined metrics bubble chart
            html.Div([
                dcc.Graph(
                    figure=px.scatter(
                        country_agg, 
                        x='Total Search Results', 
                        y='Total Attachments',
                        size='Number of Agencies',
                        hover_data=['Country', 'Number of Agencies'],
                        title='Search Results vs Attachments by Country (bubble size = number of agencies)',
                        labels={
                            'Total Search Results': 'Total Search Results',
                            'Total Attachments': 'Total Attachments'
                        },
                        color='Country',
                        color_discrete_map=color_map,
                        height=bar_height
                    ).update_layout(
                        showlegend=True,
                        hovermode='closest',
                        hoverlabel=dict(bgcolor="white", font_size=12),
                        legend=dict(
                            orientation="v",
                            yanchor="top",
                            y=0.99,
                            xanchor="left",
                            x=1.01,
                            bgcolor="rgba(255,255,255,0.8)",
                            bordercolor="rgba(0,0,0,0.2)",
                            borderwidth=1
                        ),
                        margin=dict(r=200)
                    ).update_traces(
                        hovertemplate='<b>%{customdata[0]}</b><br>' +
                                      'Agencies: %{customdata[1]}<br>' +
                                      'Search Results: %{x:,}<br>' +
                                      'Attachments: %{y:,}<extra></extra>'
                    )
                )
            ], style={'width': '48%', 'display': 'inline-block', 'marginLeft': '2%'}),
        ], style={'marginTop': '20px'})
    ])

def render_top_20_tab():
    # Get color map for consistent colors
    color_map = get_country_color_map(df['country'].tolist())
    
    # Get top 20 by search results
    top_20_results = df.nlargest(20, 'rows').copy()
    top_20_results['rank_results'] = range(1, 21)
    
    # Get top 20 by attachments
    top_20_attachments = df.nlargest(20, 'attachments').copy()
    top_20_attachments['rank_attachments'] = range(1, 21)
    
    # Get top 20 by efficiency (attachment rate)
    df_with_rate = df.copy()
    df_with_rate['attachment_rate'] = (df_with_rate['attachments'] / df_with_rate['rows'] * 100).fillna(0)
    df_with_rate = df_with_rate[df_with_rate['rows'] >= 10]  # Filter out agencies with too few results
    top_20_efficiency = df_with_rate.nlargest(20, 'attachment_rate').copy()
    top_20_efficiency['rank_efficiency'] = range(1, 21)
    
    return html.Div([
        html.H3('Top 20 Agencies Analysis', style={'textAlign': 'center', 'marginBottom': '30px'}),
        
        # Three columns for different rankings
        html.Div([
            # Top 20 by Search Results
            html.Div([
                html.H4('Top 20 by Search Results', style={'textAlign': 'center', 'marginBottom': '20px'}),
                dcc.Graph(
                    figure=go.Figure(data=[
                        go.Bar(
                            y=top_20_results['source'],
                            x=top_20_results['rows'],
                            orientation='h',
                            marker_color=[color_map[c] for c in top_20_results['country']],
                            text=[f"#{r}: {v:,}" for r, v in zip(top_20_results['rank_results'], top_20_results['rows'])],
                            textposition='outside',
                            textfont_size=10,
                            hovertemplate='<b>%{y}</b><br>Rank: #%{customdata[0]}<br>Country: %{customdata[1]}<br>Search Results: %{x:,}<extra></extra>',
                            customdata=list(zip(top_20_results['rank_results'], top_20_results['country']))
                        )
                    ]).update_layout(
                        height=700,
                        margin=dict(l=250, r=100, t=50, b=50),
                        xaxis_title='Number of Search Results',
                        yaxis={'categoryorder': 'array', 'categoryarray': top_20_results['source'].iloc[::-1].tolist()},
                        showlegend=False,
                        hovermode='y unified',
                        hoverlabel=dict(bgcolor="white", font_size=12)
                    ).update_yaxes(
                        ticktext=[f"{src} <span style='color:{color_map[country]}; font-size:10px'>({country})</span>" 
                                 for src, country in zip(top_20_results['source'], top_20_results['country'])],
                        tickvals=top_20_results['source']
                    )
                )
            ], style={'width': '32%', 'display': 'inline-block', 'marginRight': '1%'}),
            
            # Top 20 by Attachments
            html.Div([
                html.H4('Top 20 by Downloaded Attachments', style={'textAlign': 'center', 'marginBottom': '20px'}),
                dcc.Graph(
                    figure=go.Figure(data=[
                        go.Bar(
                            y=top_20_attachments['source'],
                            x=top_20_attachments['attachments'],
                            orientation='h',
                            marker_color=[color_map[c] for c in top_20_attachments['country']],
                            text=[f"#{r}: {v:,}" for r, v in zip(top_20_attachments['rank_attachments'], top_20_attachments['attachments'])],
                            textposition='outside',
                            textfont_size=10,
                            hovertemplate='<b>%{y}</b><br>Rank: #%{customdata[0]}<br>Country: %{customdata[1]}<br>Attachments: %{x:,}<extra></extra>',
                            customdata=list(zip(top_20_attachments['rank_attachments'], top_20_attachments['country']))
                        )
                    ]).update_layout(
                        height=700,
                        margin=dict(l=250, r=100, t=50, b=50),
                        xaxis_title='Number of Attachments',
                        yaxis={'categoryorder': 'array', 'categoryarray': top_20_attachments['source'].iloc[::-1].tolist()},
                        showlegend=False,
                        hovermode='y unified',
                        hoverlabel=dict(bgcolor="white", font_size=12)
                    ).update_yaxes(
                        ticktext=[f"{src} <span style='color:{color_map[country]}; font-size:10px'>({country})</span>" 
                                 for src, country in zip(top_20_attachments['source'], top_20_attachments['country'])],
                        tickvals=top_20_attachments['source']
                    )
                )
            ], style={'width': '32%', 'display': 'inline-block', 'marginLeft': '1%', 'marginRight': '1%'}),
            
            # Top 20 by Efficiency
            html.Div([
                html.H4('Top 20 by Attachment Rate (%)', style={'textAlign': 'center', 'marginBottom': '20px'}),
                html.P('(Agencies with ≥10 search results)', style={'textAlign': 'center', 'fontSize': '12px', 'color': '#666', 'marginTop': '-15px'}),
                dcc.Graph(
                    figure=go.Figure(data=[
                        go.Bar(
                            y=top_20_efficiency['source'],
                            x=top_20_efficiency['attachment_rate'],
                            orientation='h',
                            marker_color=[color_map[c] for c in top_20_efficiency['country']],
                            text=[f"#{r}: {v:.1f}%" for r, v in zip(top_20_efficiency['rank_efficiency'], top_20_efficiency['attachment_rate'])],
                            textposition='outside',
                            textfont_size=10,
                            hovertemplate='<b>%{y}</b><br>Rank: #%{customdata[0]}<br>Country: %{customdata[1]}<br>Attachment Rate: %{x:.1f}%<br>Results: %{customdata[2]:,}<br>Attachments: %{customdata[3]:,}<extra></extra>',
                            customdata=list(zip(top_20_efficiency['rank_efficiency'], top_20_efficiency['country'], 
                                              top_20_efficiency['rows'], top_20_efficiency['attachments']))
                        )
                    ]).update_layout(
                        height=700,
                        margin=dict(l=250, r=100, t=50, b=50),
                        xaxis_title='Attachment Rate (%)',
                        yaxis={'categoryorder': 'array', 'categoryarray': top_20_efficiency['source'].iloc[::-1].tolist()},
                        showlegend=False,
                        hovermode='y unified',
                        hoverlabel=dict(bgcolor="white", font_size=12)
                    ).update_yaxes(
                        ticktext=[f"{src} <span style='color:{color_map[country]}; font-size:10px'>({country})</span>" 
                                 for src, country in zip(top_20_efficiency['source'], top_20_efficiency['country'])],
                        tickvals=top_20_efficiency['source']
                    )
                )
            ], style={'width': '32%', 'display': 'inline-block', 'marginLeft': '1%'}),
        ], style={'marginBottom': '40px'}),
        
        # Summary comparison
        html.Div([
            html.H4('Top 20 Comparison', style={'textAlign': 'center', 'marginBottom': '20px'}),
            dcc.Graph(
                figure=px.scatter(
                    top_20_results, 
                    x='rows', 
                    y='attachments',
                    color='country',
                    color_discrete_map=color_map,
                    size='rows',
                    hover_data=['source', 'country'],
                    title='Top 20 Agencies by Search Results (size = search results)',
                    labels={
                        'rows': 'Total Search Results',
                        'attachments': 'Total Attachments',
                        'country': 'Country'
                    },
                    height=600
                ).update_layout(
                    hovermode='closest',
                    hoverlabel=dict(bgcolor="white", font_size=12),
                    legend=dict(
                        orientation="v",
                        yanchor="top",
                        y=0.99,
                        xanchor="left",
                        x=1.01,
                        bgcolor="rgba(255,255,255,0.8)",
                        bordercolor="rgba(0,0,0,0.2)",
                        borderwidth=1
                    ),
                    margin=dict(r=200)
                ).update_traces(
                    hovertemplate='<b>%{customdata[0]}</b><br>' +
                                  'Country: %{customdata[1]}<br>' +
                                  'Search Results: %{x:,}<br>' +
                                  'Attachments: %{y:,}<extra></extra>',
                    marker=dict(
                        sizemode='diameter',
                        sizeref=2.*max(top_20_results['rows'])/(40.**2),
                        sizemin=4
                    )
                )
            )
        ])
    ])

def render_all_agencies_tab():
    # Get color map for consistent colors
    color_map = get_country_color_map(df['country'].tolist())
    
    return html.Div([
        html.H3('All Agencies View', style={'textAlign': 'center', 'marginBottom': '30px'}),
        
        html.Div([
            html.Label('Sort by:', style={'marginRight': '10px', 'display': 'inline-block'}),
            dcc.RadioItems(
                id='sort-radio',
                options=[
                    {'label': 'Search Results', 'value': 'rows'},
                    {'label': 'Attachments', 'value': 'attachments'},
                    {'label': 'Country', 'value': 'country'},
                    {'label': 'Agency Name', 'value': 'source'}
                ],
                value='rows',
                style={'display': 'inline-block'},
                inputStyle={'marginLeft': '20px', 'marginRight': '5px'},
                labelStyle={'marginRight': '15px'}
            ),
        ], style={'marginBottom': '20px', 'textAlign': 'center'}),
        
        dcc.Graph(id='all-agencies-graph-main')
    ])

def render_data_table_tab():
    # Prepare data for table
    table_df = df.copy()
    table_df = table_df[['country', 'source', 'rows', 'attachments']]
    table_df.columns = ['Country', 'Agency', 'Search Results', 'Attachments']
    table_df = table_df.sort_values(['Country', 'Search Results'], ascending=[True, False])
    
    return html.Div([
        html.H3('Detailed Data Table', style={'textAlign': 'center', 'marginBottom': '30px'}),
        
        dash_table.DataTable(
            id='data-table',
            columns=[{"name": i, "id": i} for i in table_df.columns],
            data=table_df.to_dict('records'),
            filter_action="native",
            sort_action="native",
            page_action="native",
            page_current=0,
            page_size=20,
            style_cell={
                'textAlign': 'left',
                'padding': '10px',
                'fontFamily': 'Arial, sans-serif',
                'fontSize': '14px'
            },
            style_header={
                'backgroundColor': '#4c72b0',
                'color': 'white',
                'fontWeight': 'bold'
            },
            style_data_conditional=[
                {
                    'if': {'row_index': 'odd'},
                    'backgroundColor': '#f9f9f9'
                }
            ],
            style_table={'overflowX': 'auto'},
            export_format='csv',
            export_headers='display'
        )
    ])

# --- 6. CALLBACKS ---

@app.callback(
    Output('tab-content', 'children'),
    Input('main-tabs', 'value')
)
def render_tab_content(active_tab):
    if df.empty:
        return html.Div("No data available to display.")
    
    if active_tab == 'per-country':
        return render_per_country_tab()
    elif active_tab == 'top-20':
        return render_top_20_tab()
    elif active_tab == 'all-agencies':
        return render_all_agencies_tab()
    elif active_tab == 'data-table':
        return render_data_table_tab()

@app.callback(
    Output('all-agencies-graph-main', 'figure'),
    Input('sort-radio', 'value'),
    prevent_initial_call=False
)
def update_all_agencies_graph(sort_by):
    if df.empty:
        return go.Figure()
    
    # Sort dataframe based on selection
    if sort_by == 'rows':
        df_sorted = df.sort_values(by='rows', ascending=False)
    elif sort_by == 'attachments':
        df_sorted = df.sort_values(by='attachments', ascending=False)
    elif sort_by == 'country':
        df_sorted = df.sort_values(by=['country', 'rows'], ascending=[True, False])
    else:  # source
        df_sorted = df.sort_values(by='source', ascending=True)
    
    # Get color map for consistent colors
    color_map = get_country_color_map(df['country'].tolist())
    
    # Create figure with subplots for better visualization
    fig = go.Figure()
    
    # Create a list of colors for each agency based on their country
    bar_colors = [color_map[country] for country in df_sorted['country']]
    
    # Add bars for search results
    fig.add_trace(go.Bar(
        name='Search Results',
        y=df_sorted['source'],
        x=df_sorted['rows'],
        orientation='h',
        marker_color=bar_colors,
        marker_opacity=0.8,
        hovertemplate='<b>%{y}</b><br>Country: %{customdata}<br>Search Results: %{x:,}<extra></extra>',
        customdata=df_sorted['country'],
        text=df_sorted['rows'].apply(lambda x: f'{x:,}' if x > 0 else ''),
        texttemplate='%{text}',
        textposition='outside',
        textfont_size=9,
        offsetgroup=1
    ))
    
    # Add bars for attachments with slight transparency
    fig.add_trace(go.Bar(
        name='Downloaded Attachments',
        y=df_sorted['source'],
        x=df_sorted['attachments'],
        orientation='h',
        marker_color=bar_colors,
        marker_opacity=0.5,
        marker_pattern_shape="/",
        hovertemplate='<b>%{y}</b><br>Country: %{customdata}<br>Attachments: %{x:,}<extra></extra>',
        customdata=df_sorted['country'],
        text=df_sorted['attachments'].apply(lambda x: f'{x:,}' if x > 0 else ''),
        texttemplate='%{text}',
        textposition='outside',
        textfont_size=9,
        offsetgroup=2
    ))
    
    # Add country labels with colors
    ticktext = []
    for src, country in zip(df_sorted['source'], df_sorted['country']):
        color = color_map[country]
        ticktext.append(
            f"{src} <span style='color:{color}; font-weight:bold; font-size:11px'>● {country}</span>"
        )
    
    fig.update_yaxes(
        ticktext=ticktext,
        tickvals=df_sorted['source']
    )
    
    # Update title based on sort
    sort_labels = {
        'rows': 'sorted by Search Results',
        'attachments': 'sorted by Attachments',
        'country': 'sorted by Country',
        'source': 'sorted by Agency Name'
    }
    
    fig.update_layout(
        title=f'Search Results and Attachments by Agency ({sort_labels.get(sort_by, "sorted")})',
        barmode='group',
        height=max(800, len(df) * 35),
        margin=dict(l=400, r=150, t=80, b=50),
        xaxis_title='Count',
        yaxis_title='',
        yaxis={'categoryorder': 'array', 'categoryarray': df_sorted['source'].iloc[::-1].tolist()},
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hovermode='y unified',
        hoverlabel=dict(bgcolor="white", font_size=12),
        plot_bgcolor='rgba(240,240,240,0.3)',
        bargap=0.2,
        bargroupgap=0.1
    )
    
    # Add gridlines for better readability
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(200,200,200,0.5)')
    fig.update_yaxes(showgrid=False)
    
    return fig

# --- 7. RUN THE APP ---
if __name__ == '__main__':
    # The host='0.0.0.0' makes it accessible from your main Windows machine
    # by navigating to your WSL IP address.
    app.run_server(debug=True, host='0.0.0.0')