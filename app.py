import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title='Investing Strategy', layout='wide')

universe = [
    ('Canada','CNQ','Canadian Natural Resources','Energy',8.7,8.7),
    ('Canada','TOU','Tourmaline Oil','Energy',8.6,8.6),
    ('Canada','ENB','Enbridge','Pipelines',8.1,7.0),
    ('Canada','RY','Royal Bank','Banks',8.4,7.0),
    ('Canada','EQB','EQB','Banks',8.2,8.2),
    ('Canada','ATD','Alimentation Couche-Tard','Consumer Staples',8.4,7.0),
    ('Canada','DOL','Dollarama','Consumer Staples',8.3,6.9),
    ('Canada','SHOP','Shopify','Software',8.1,7.2),
    ('Canada','CSU','Constellation Software','Software',9.0,8.0),
    ('Canada','BAM','Brookfield Asset Management','Financial Platforms',8.0,7.1),
    ('Canada','AEM','Agnico Eagle','Materials',8.0,7.5),
    ('USA','NVDA','NVIDIA','Semis / AI',9.5,9.2),
    ('USA','MSFT','Microsoft','Software',9.4,8.9),
    ('USA','AVGO','Broadcom','Semis / AI',9.1,8.8),
    ('USA','GOOGL','Alphabet','Communication / Platforms',8.8,8.0),
    ('USA','AMZN','Amazon','Communication / Platforms',8.7,8.3),
    ('USA','META','Meta Platforms','Communication / Platforms',8.8,8.4),
    ('USA','AAPL','Apple','Consumer Discretionary',8.7,7.4),
    ('USA','AMD','AMD','Semis / AI',8.5,8.0),
    ('USA','TSM','TSMC','Semis / AI',8.9,8.1),
    ('USA','ASML','ASML','Semis / AI',9.0,8.2),
    ('USA','COST','Costco','Consumer Staples',8.8,7.8),
    ('USA','LLY','Eli Lilly','Healthcare',9.0,8.0),
    ('USA','JPM','JPMorgan','Banks',8.2,7.2),
    ('USA','BX','Blackstone','Financial Platforms',8.1,7.4),
    ('USA','CAT','Caterpillar','Industrials',8.1,7.4),
]

sector_list = [
    'Energy','Pipelines','Banks','Industrials','Consumer Staples','Consumer Discretionary',
    'Software','Semis / AI','Financial Platforms','Healthcare','Materials','Communication / Platforms'
]


def clamp(n: float) -> float:
    return round(max(0, min(10, n)), 1)


def sector_score(sector: str, oil: float, us10y: float, ca10y: float, breadth: str, credit: str) -> float:
    high_rates = us10y > 4.5 or ca10y > 3.8
    if sector == 'Energy':
        return clamp(5 + (2 if oil > 95 else 1 if oil > 85 else 0) + (0.5 if breadth == 'Narrow' else 0) - (0.5 if ca10y > 4 else 0))
    if sector == 'Pipelines':
        return clamp(6 + (1 if oil > 85 else 0) + (0.5 if credit == 'Yes' else 0))
    if sector == 'Banks':
        return clamp(7 - (2 if credit == 'Yes' else 1 if credit == 'Watch' else 0) - (0.7 if ca10y > 3.8 else 0) + (0.5 if breadth == 'Broad' else 0))
    if sector == 'Industrials':
        return clamp(7 + (1 if breadth == 'Broad' else 0.3 if breadth == 'Mixed' else -0.5) - (0.5 if high_rates else 0))
    if sector == 'Consumer Staples':
        return clamp(7.5 + (0.5 if credit != 'No' else 0) - (0.3 if breadth == 'Broad' else 0))
    if sector == 'Consumer Discretionary':
        return clamp(6.5 + (1 if breadth == 'Broad' else 0 if breadth == 'Mixed' else -1) - (0.6 if high_rates else 0))
    if sector == 'Software':
        return clamp(6.8 + (1.2 if us10y < 4 else 0) + (0.7 if breadth == 'Broad' else -0.8 if breadth == 'Narrow' else 0) - (0.7 if credit == 'Yes' else 0))
    if sector == 'Semis / AI':
        return clamp(7.2 + (1 if us10y < 4.3 else 0) + (0.8 if breadth == 'Broad' else 0) - (0.5 if credit == 'Yes' else 0))
    if sector == 'Financial Platforms':
        return clamp(6.8 + (0.5 if breadth == 'Broad' else 0) - (1.2 if credit == 'Yes' else 0.6 if credit == 'Watch' else 0) - (0.4 if high_rates else 0))
    if sector == 'Healthcare':
        return clamp(7.8 + (0.3 if credit != 'No' else 0))
    if sector == 'Materials':
        return clamp(6.8 + (0.6 if oil > 85 else 0) + (0.3 if breadth == 'Narrow' else 0))
    return clamp(7 + (0.8 if breadth == 'Broad' else 0) - (0.5 if high_rates else 0))


def signal(score: float) -> str:
    if score >= 8.7:
        return 'Buy'
    if score >= 7.6:
        return 'Watch'
    return 'Avoid'


def mode(q: float, o: float) -> str:
    if q - o > 0.8:
        return 'Core'
    if o - q > 0.8:
        return 'Tactical'
    return 'Hybrid'


def regime(oil: float, us10y: float, ca10y: float, breadth: str, credit: str) -> str:
    if oil > 85 and ca10y > 3.3 and credit != 'No':
        return 'Commodity / inflation regime'
    if us10y < 4 and ca10y < 3.2 and breadth == 'Broad':
        return 'Falling-rate risk-on'
    return 'Mixed transition'


with st.sidebar:
    st.title('Investing Strategy')
    oil = st.number_input('WTI oil', value=95.7, step=0.1)
    us10y = st.number_input('US 10Y yield (%)', value=4.3, step=0.1)
    ca10y = st.number_input('Canada 10Y yield (%)', value=3.5, step=0.1)
    fed = st.number_input('Fed rate (%)', value=4.5, step=0.1)
    boc = st.number_input('BoC rate (%)', value=2.25, step=0.1)
    breadth = st.selectbox('Market breadth', ['Broad', 'Mixed', 'Narrow'], index=1)
    credit = st.selectbox('Credit stress', ['No', 'Watch', 'Yes'], index=1)
    st.divider()
    quality_weight = st.slider('Quality weight', 0.0, 1.0, 0.45, 0.05)
    opportunity_weight = st.slider('Opportunity weight', 0.0, 1.0, 0.35, 0.05)
    macro_weight = st.slider('Macro weight', 0.0, 1.0, 0.20, 0.05)
    total = quality_weight + opportunity_weight + macro_weight
    st.caption(f'Total weight: {total:.2f}')

current_regime = regime(oil, us10y, ca10y, breadth, credit)

sector_rows = []
for s in sector_list:
    sector_rows.append({'Sector': s, 'Score': sector_score(s, oil, us10y, ca10y, breadth, credit)})
sector_df = pd.DataFrame(sector_rows).sort_values('Score', ascending=False)

data_rows = []
for region, ticker, company, sector, q, o in universe:
    macro = sector_score(sector, oil, us10y, ca10y, breadth, credit)
    final_score = clamp(q * quality_weight + o * opportunity_weight + macro * macro_weight)
    data_rows.append({
        'Region': region,
        'Ticker': ticker,
        'Company': company,
        'Sector': sector,
        'Quality': q,
        'Opportunity': o,
        'Macro Fit': macro,
        'Final Score': final_score,
        'Signal': signal(final_score),
        'Mode': mode(q, o),
    })

stocks_df = pd.DataFrame(data_rows).sort_values('Final Score', ascending=False).reset_index(drop=True)
stocks_df.index = stocks_df.index + 1
stocks_df['Rank'] = stocks_df.index

c1, c2, c3, c4 = st.columns(4)
c1.metric('Regime', current_regime)
c2.metric('Top stock', stocks_df.iloc[0]['Ticker'])
c3.metric('Top score', f"{stocks_df.iloc[0]['Final Score']:.1f}")
c4.metric('Best sectors', ', '.join(sector_df.head(2)['Sector'].tolist()))

left, right = st.columns([1.1, 1])
with left:
    st.subheader('Sector leadership')
    fig = px.bar(sector_df.sort_values('Score'), x='Score', y='Sector', orientation='h', range_x=[0, 10])
    fig.update_layout(height=500, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader('Top 10 now')
    st.dataframe(stocks_df[['Rank', 'Ticker', 'Company', 'Sector', 'Final Score', 'Signal']].head(10), use_container_width=True, hide_index=True)

st.subheader('Ranked universe')
region_filter = st.multiselect('Filter by region', sorted(stocks_df['Region'].unique()), default=sorted(stocks_df['Region'].unique()))
signal_filter = st.multiselect('Filter by signal', ['Buy', 'Watch', 'Avoid'], default=['Buy', 'Watch', 'Avoid'])
filtered = stocks_df[stocks_df['Region'].isin(region_filter) & stocks_df['Signal'].isin(signal_filter)]
st.dataframe(filtered[['Rank', 'Ticker', 'Company', 'Region', 'Sector', 'Quality', 'Opportunity', 'Macro Fit', 'Final Score', 'Signal', 'Mode']], use_container_width=True, hide_index=True)

st.subheader('Deploy this app')
st.code('pip install streamlit pandas plotly\nstreamlit run app.py')
st.write('For a shareable browser link, push this file to GitHub and deploy it on Streamlit Community Cloud.')
