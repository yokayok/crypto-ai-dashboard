import streamlit as st
import requests
import json
import os
from datetime import datetime, timedelta

# Page config
st.set_page_config(
    page_title="AI Crypto Research Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .analysis-box {
        background: #1e1e2e;
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-top: 1rem;
    }
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 2rem;
        font-weight: bold;
    }
    .stTextInput>div>div>input {
        border-radius: 2rem;
        border: 2px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🤖 AI Crypto Research Dashboard</h1>', unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #666; font-size: 1.1rem;'>Powered by AI-driven analysis & real-time market data</p>", unsafe_allow_html=True)

# Initialize session state
if 'analysis_history' not in st.session_state:
    st.session_state.analysis_history = []

# Sidebar - Settings
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    
    # API Key input (MiMo)
    mimmo_api_key = st.text_input(
        "🔑 MiMo API Key (Optional)",
        type="password",
        placeholder="sk-xxxx...",
        help="Leave empty to use demo mode"
    )
    
    st.markdown("---")
    st.markdown("### 📊 Analysis Mode")
    analysis_depth = st.select_slider(
        "Depth",
        options=["Quick", "Standard", "Deep"],
        value="Standard"
    )
    
    st.markdown("---")
    st.markdown("### 📝 About")
    st.info("""
    This dashboard uses AI to analyze cryptocurrency 
    tokens and provide insights based on:
    - Market data & price trends
    - On-chain metrics
    - Social sentiment analysis
    
    Built with ❤️ by an AI enthusiast
    """)

# Main content
st.markdown("---")

# Token Input Section
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    token_symbol = st.text_input(
        "🔍 Enter Token Symbol",
        placeholder="e.g., BTC, ETH, SOL, DRB...",
        key="token_input"
    ).upper().strip()

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("🚀 Analyze Token", use_container_width=True)

with col3:
    st.markdown("<br>", unsafe_allow_html=True)
    clear_btn = st.button("🗑️ Clear History", use_container_width=True)

if clear_btn:
    st.session_state.analysis_history = []
    st.rerun()

# Mock AI Analysis Function
def analyze_with_ai(token_data, depth="Standard"):
    """Simulate AI analysis - replace with real MiMo API call"""
    
    price = token_data.get('current_price', 0)
    change_24h = token_data.get('price_change_percentage_24h', 0)
    market_cap = token_data.get('market_cap', 0)
    volume = token_data.get('total_volume', 0)
    
    # Simple rule-based logic for demo
    signals = []
    risk_score = 5
    
    if change_24h > 10:
        signals.append("📈 Strong bullish momentum detected")
        risk_score -= 1
    elif change_24h > 5:
        signals.append("📊 Moderate upward trend")
        risk_score -= 0.5
    elif change_24h < -10:
        signals.append("📉 Significant decline - potential buying opportunity")
        risk_score += 1
    elif change_24h < -5:
        signals.append("⚠️ Downward pressure observed")
        risk_score += 0.5
    else:
        signals.append("➡️ Stable price action")
    
    if market_cap > 1_000_000_000:
        signals.append("🏢 Large-cap asset - established project")
        risk_score -= 1
    elif market_cap > 100_000_000:
        signals.append("📊 Mid-cap project - moderate stability")
        risk_score -= 0.5
    else:
        signals.append("🆕 Small-cap / emerging token - higher risk/reward")
        risk_score += 1.5
    
    if volume > 100_000_000:
        signals.append("💧 High liquidity - easy entry/exit")
        risk_score -= 0.5
    elif volume < 1_000_000:
        signals.append("⚠️ Low liquidity - be cautious")
        risk_score += 1
    
    # Generate AI insight
    if risk_score <= 3:
        insight = "🟢 **LOW RISK** - This appears to be a relatively stable asset with strong fundamentals. Consider DCA strategy for long-term holding."
    elif risk_score <= 5:
        insight = "🟡 **MODERATE RISK** - Balanced risk/reward profile. Good for diversified portfolio allocation. Monitor market conditions closely."
    elif risk_score <= 7:
        insight = "🟠 **ELEVATED RISK** - Higher volatility expected. Suitable for experienced traders only. Consider position sizing carefully."
    else:
        insight = "🔴 **HIGH RISK** - Speculative asset with significant volatility. Only invest what you can afford to lose completely."
    
    return {
        "signals": signals,
        "risk_score": min(10, max(1, risk_score)),
        "insight": insight,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# Fetch token data from CoinGecko
def fetch_token_data(symbol):
    """Fetch real-time token data from CoinGecko"""
    try:
        # Search for token ID
        search_url = f"https://api.coingecko.com/api/v3/search?query={symbol}"
        search_resp = requests.get(search_url, timeout=10)
        search_data = search_resp.json()
        
        if not search_data.get('coins'):
            return None
        
        # Get first match
        coin_id = search_data['coins'][0]['id']
        
        # Get detailed data
        price_url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
        params = {
            'localization': 'false',
            'tickers': 'false',
            'market_data': 'true',
            'community_data': 'false',
            'developer_data': 'false',
            'sparkline': 'false'
        }
        
        price_resp = requests.get(price_url, params=params, timeout=10)
        data = price_resp.json()
        
        market_data = data.get('market_data', {})
        
        return {
            'name': data.get('name', 'Unknown'),
            'symbol': data.get('symbol', symbol).upper(),
            'image': data.get('image', {}).get('large', ''),
            'current_price': market_data.get('current_price', {}).get('usd', 0),
            'price_change_24h': market_data.get('price_change_24h', 0),
            'price_change_percentage_24h': market_data.get('price_change_percentage_24h', 0),
            'market_cap': market_data.get('market_cap', {}).get('usd', 0),
            'total_volume': market_data.get('total_volume', {}).get('usd', 0),
            'high_24h': market_data.get('high_24h', {}).get('usd', 0),
            'low_24h': market_data.get('low_24h', {}).get('usd', 0),
            'ath': market_data.get('ath', {}).get('usd', 0),
            'ath_change_percentage': market_data.get('ath_change_percentage', {}).get('usd', 0),
            'circulating_supply': market_data.get('circulating_supply', 0),
            'total_supply': market_data.get('total_supply', 0),
            'last_updated': market_data.get('last_updated', '')
        }
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        return None

# Analysis logic
if analyze_btn and token_symbol:
    with st.spinner(f"🔍 Analyzing {token_symbol}..."):
        token_data = fetch_token_data(token_symbol)
        
        if token_data:
            # Run AI analysis
            ai_result = analyze_with_ai(token_data, analysis_depth)
            
            # Store in history
            st.session_state.analysis_history.insert(0, {
                "token": token_symbol,
                "data": token_data,
                "analysis": ai_result
            })
            
            # Display results
            st.success(f"✅ Analysis complete for {token_data['name']} ({token_data['symbol']})")
            
            # Token Header with Image
            col_img, col_info = st.columns([1, 3])
            with col_img:
                if token_data.get('image'):
                    st.image(token_data['image'], width=120)
            
            with col_info:
                st.markdown(f"""
                <h2 style='margin: 0;'>{token_data['name']} <span style='color: #667eea;'>({token_data['symbol']})</span></h2>
                <p style='color: #888; margin: 0;'>Last updated: {token_data.get('last_updated', 'N/A')[:10]}</p>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Metrics Grid
            m1, m2, m3, m4 = st.columns(4)
            
            with m1:
                st.metric(
                    "💰 Price",
                    f"${token_data['current_price']:,.6f}" if token_data['current_price'] < 1 else f"${token_data['current_price']:,.2f}",
                    f"{token_data['price_change_percentage_24h']:.2f}%"
                )
            
            with m2:
                market_cap_b = token_data['market_cap'] / 1_000_000_000
                st.metric("🏢 Market Cap", f"${market_cap_b:.2f}B")
            
            with m3:
                volume_m = token_data['total_volume'] / 1_000_000
                st.metric("📊 24h Volume", f"${volume_m:.1f}M")
            
            with m4:
                risk_score = ai_result['risk_score']
                risk_color = "🟢" if risk_score <= 4 else "🟡" if risk_score <= 6 else "🟠" if risk_score <= 8 else "🔴"
                st.metric(f"⚠️ Risk Score", f"{risk_color} {risk_score}/10")
            
            st.markdown("---")
            
            # Price Range
            st.markdown("### 📈 24h Trading Range")
            low = token_data['low_24h']
            high = token_data['high_24h']
            current = token_data['current_price']
            
            if high > low:
                progress = (current - low) / (high - low)
                st.progress(progress, text=f"Low: ${low:.6f} | Current: ${current:.6f} | High: ${high:.6f}")
            
            # ATH Info
            st.markdown(f"""
            <div style='background: #1e1e2e; padding: 1rem; border-radius: 0.5rem; margin-top: 1rem;'>
                <strong>🏔️ All Time High:</strong> ${token_data['ath']:,.6f} 
                <span style='color: {"#4CAF50" if token_data["ath_change_percentage"] > -50 else "#FF9800" if token_data["ath_change_percentage"] > -80 else "#F44336"};'>
                    ({token_data['ath_change_percentage']:.1f}% from ATH)
                </span>
            </div>
            """, unsafe_allow_html=True)
            
            # AI Analysis Section
            st.markdown("---")
            st.markdown("### 🤖 AI Analysis")
            
            col_ai1, col_ai2 = st.columns([1, 2])
            
            with col_ai1:
                # Risk Gauge (simple visualization)
                risk = ai_result['risk_score']
                color = "#4CAF50" if risk <= 4 else "#FF9800" if risk <= 6 else "#F44336"
                st.markdown(f"""
                <div style='text-align: center; padding: 2rem; background: #1e1e2e; border-radius: 1rem;'>
                    <div style='font-size: 4rem; color: {color};'>{risk}</div>
                    <div style='font-size: 1.2rem;'>Risk Score</div>
                    <div style='margin-top: 1rem; color: #888;'>
                        {"Low Risk" if risk <= 4 else "Moderate Risk" if risk <= 6 else "High Risk"}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_ai2:
                st.markdown(f"""
                <div class='analysis-box'>
                    <h4 style='margin-top: 0; color: #667eea;'>📋 Key Signals</h4>
                    {"<br>".join([f"• {s}" for s in ai_result['signals']])}
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class='analysis-box' style='border-left-color: {"#4CAF50" if risk <= 4 else "#FF9800" if risk <= 6 else "#F44336"};'>
                    <h4 style='margin-top: 0; color: #667eea;'>💡 AI Insight</h4>
                    <p>{ai_result['insight']}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Supply Info
            if token_data.get('circulating_supply'):
                st.markdown("---")
                st.markdown("### 🔄 Supply Metrics")
                
                circ = token_data['circulating_supply']
                total = token_data.get('total_supply', circ)
                
                if total > 0:
                    st.progress(circ/total, text=f"Circulating: {circ:,.0f} / Total: {total:,.0f}")
        else:
            st.error(f"❌ Token '{token_symbol}' not found. Try another symbol.")

# History Section
if st.session_state.analysis_history:
    st.markdown("---")
    st.markdown("### 📜 Recent Analyses")
    
    for idx, item in enumerate(st.session_state.analysis_history[:5]):
        with st.expander(f"📊 {item['data']['name']} ({item['data']['symbol']}) - {item['analysis']['timestamp']}"):
            st.json({
                "price": f"${item['data']['current_price']:,.6f}",
                "change_24h": f"{item['data']['price_change_percentage_24h']:.2f}%",
                "risk_score": f"{item['analysis']['risk_score']}/10",
                "signals": item['analysis']['signals']
            })

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888; padding: 2rem;'>
    <p>🤖 Built with AI | 📊 Data from CoinGecko API</p>
    <p style='font-size: 0.9rem;'>This is a demo application. Not financial advice.</p>
</div>
""", unsafe_allow_html=True)
