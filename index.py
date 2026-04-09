import dash
from dash import html, dcc
from dash.dependencies import Input, Output

import pandas as pd
import numpy as np
 
import plotly.express as px
import plotly.graph_objects as go
import dash_bootstrap_components as dbc

from dash_bootstrap_templates import load_figure_template
# Load a Bootstrap theme for Plotly figures
load_figure_template("minty")  # options: flatly, darkly, lux, etc.


#app = dash.Dash(__name__)
app = dash.Dash(external_stylesheets=[dbc.themes.MINTY])
server = app.server

df_data = pd.read_csv('supermarket_sales.csv')

df_data['Date'] = pd.to_datetime(df_data['Date'], format='%m/%d/%Y')

df_data['City'].value_counts().index

# ✅ ADICIONE ISSO
app.layout = html.Div(children=[
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                 html.H2("WCS-COMPLIANCE", style={'textAlign': 'center', 'font-family': 'voltaire', 'color': '#333', 'font-size': '30px'}),
                 html.Hr(),
                 html.H5("Cidades:"),
                 #html.P("Funcionando 🚀"),    
                 dcc.Checklist(df_data['City'].value_counts().index, df_data['City'].value_counts().index, id='checklist-cities', inline=True, 
                 inputStyle={"margin-right": "5px", "margin-left": "20px"}),                   
                 html.H5("Variável de análise:", style={'margin-top': '30px'}),
                 dcc.RadioItems(['gross income', 'Rating'], 'gross income', id='main_variable', inline=True,
                inputStyle={"margin-right": "5px", "margin-left": "20px"}),
           
            ], style={ 'height': '90vh', 'padding': '20px', 'margin': '20px'}   )
           
            ], sm=2),
        
        dbc.Col([
             dbc.Row([
                 dbc.Col([dcc.Graph(id='city_fig'),], sm=4),
                 dbc.Col([dcc.Graph(id='gender_fig'),], sm=4),
                 dbc.Col([dcc.Graph(id='pay_fig'),], sm=4)                 
                     
                 ]),
             dbc.Row([dcc.Graph(id='income_per_date_fig'), ]),
             dbc.Row([dcc.Graph(id='income_per_product_fig'), ]),
             
             
              
            ], sm=10)
    ])
        
    
    
   
]
)
@app.callback([
    Output('city_fig', 'figure'),
    Output('pay_fig', 'figure'),
    Output('gender_fig', 'figure'),
    Output('income_per_date_fig', 'figure'),
    Output('income_per_product_fig', 'figure')
    ],
    [ 
        Input('checklist-cities', 'value'),
        Input('main_variable', 'value') 
        
    ])

def render_graphs(cities, main_variable):
    oporation = np.sum  if main_variable == 'gross income' else np.mean
    
    df_filtered = df_data[df_data['City'].isin(cities)]
    
    df_city = df_filtered.groupby('City')[main_variable].apply(oporation).to_frame().reset_index()   
    df_gender = df_filtered.groupby(['Gender','City'])[main_variable].apply(oporation).to_frame().reset_index()  
    df_payment = df_filtered.groupby('Payment')[main_variable].apply(oporation).to_frame().reset_index()
    df_income_time = df_filtered.groupby('Date')[main_variable].apply(oporation).to_frame().reset_index()
    df_product_income = df_filtered.groupby(['Product line', 'City'])[main_variable].apply(oporation).to_frame().reset_index()
    
  
    
  
    
    fig_city = px.bar(df_city, x='City', y=main_variable)
    fig_payment = px.bar(df_payment, y='Payment', x=main_variable, orientation='h' )
    fig_gender = px.bar(df_gender,  y=main_variable, x="Gender" ,color="City", barmode='group'    )
    fig_product_income = px.bar(df_product_income, x=main_variable, y="Product line", color="City", orientation='h', barmode='group'    )
    fig_income_date = px.bar(df_income_time, y=main_variable, x="Date"  )
    
   # fig_city.update_layout(margin=dict(l=20, r=0, t=20, b=20), height=200, template='plotly_dark')
   # fig_city.update_layout(margin=dict(l=20, r=0, t=20, b=20), height=200)
   #fig_payment.update_layout(margin=dict(l=20, r=0, t=20, b=20), height=200)
   
    for fig in [fig_city, fig_payment, fig_gender, fig_product_income, fig_income_date]:
       
       fig.update_layout(margin=dict(l=0, r=0, t=20, b=20), height=200, template='minty')
    
    fig_product_income.update_layout(margin=dict(l=0, r=0, t=20, b=20), height=500)
    
    return fig_city, fig_payment,fig_gender ,fig_income_date, fig_product_income



# =========  Run server  =========== #
if __name__ == "__main__":
    app.run_server(debug=False)