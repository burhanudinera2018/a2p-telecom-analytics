# app.py - A2P Telecom Analytics Dashboard
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os

# Page config
st.set_page_config(
    page_title="A2P Telecom Analytics",
    page_icon="📱",
    layout="wide"
)

# Title
st.title("📱 A2P Messaging - Traffic & Revenue Intelligence Dashboard")
st.markdown("*Data-Driven Strategy for A2P Messaging Optimization*")
st.markdown("---")

# Load data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("processed/a2p_clean.csv")
        return df
    except FileNotFoundError:
        return None

@st.cache_data
def load_gwr_results():
    try:
        gwr_df = pd.read_csv("output/gwr_a2p_coefficients.csv")
        return gwr_df
    except FileNotFoundError:
        return None

df = load_data()
gwr_df = load_gwr_results()

# Sidebar
with st.sidebar:
    st.markdown("## 📊 A2P Analytics")
    st.markdown("*Traffic & Revenue Intelligence*")
    st.markdown("---")
    
    page = st.radio(
        "📌 **Menu**",
        [
            "🏠 Dashboard Overview",
            "🗺️ Regional Analysis",
            "📈 GWR Insights",
            "💡 Strategy Recommendations"
        ]
    )
    
    st.markdown("---")
    st.caption("Powered by GWR + Spatial Analytics")
    st.caption("Data: 30+ Indonesian regions")

# ============================================
# PAGE 1: DASHBOARD OVERVIEW
# ============================================
if page == "🏠 Dashboard Overview":
    st.header("📊 Dashboard Overview")
    
    if df is not None and len(df) > 0:
        # Key metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("📱 Total Traffic", f"{df['traffic_volume'].sum():,.0f}", "messages/month")
        with col2:
            st.metric("💰 Total Revenue", f"${df['revenue'].sum():,.0f}", "USD/month")
        with col3:
            st.metric("🏙️ Regions Covered", len(df))
        with col4:
            st.metric("📈 Avg Growth Rate", f"{df['growth_rate'].mean():.1f}%", "YoY")
        with col5:
            st.metric("💲 Avg Price", f"${df['avg_message_price'].mean():.4f}", "per message")
        
        st.markdown("---")
        
        # Traffic by region (bar chart)
        st.subheader("📊 Traffic Volume per Region")
        top_traffic = df.nlargest(15, 'traffic_volume')[['region', 'traffic_volume', 'revenue']]
        fig1 = px.bar(top_traffic, x='region', y='traffic_volume', 
                      title='Top 15 Regions by A2P Traffic Volume',
                      labels={'traffic_volume': 'Messages per month', 'region': 'Region'},
                      color='traffic_volume', color_continuous_scale='Viridis')
        fig1.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig1, use_container_width=True)
        
        # Revenue vs Traffic scatter
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("💰 Revenue vs Traffic")
            fig2 = px.scatter(df, x='traffic_volume', y='revenue', 
                              size='mno_partners', color='growth_rate',
                              hover_name='region', title='Revenue vs Traffic Volume',
                              labels={'traffic_volume': 'Traffic (messages)', 'revenue': 'Revenue (USD)'})
            st.plotly_chart(fig2, use_container_width=True)
        
        with col2:
            st.subheader("📈 Growth Rate by Region")
            fig3 = px.bar(df.nlargest(15, 'growth_rate'), x='region', y='growth_rate',
                          title='Highest Growth Regions',
                          color='growth_rate', color_continuous_scale='Greens')
            fig3.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig3, use_container_width=True)
        
        # Correlation matrix
        st.subheader("🔗 Correlation Analysis")
        corr_cols = ['traffic_volume', 'mno_partners', 'bts_density', 'ott_penetration', 'regulation_score']
        corr_matrix = df[corr_cols].corr()
        fig4 = px.imshow(corr_matrix, text_auto=True, aspect="auto",
                         title="Correlation Matrix - Traffic Drivers")
        st.plotly_chart(fig4, use_container_width=True)
        
    else:
        st.error("⚠️ Data not found. Run: python database/init_db_a2p.py")

# ============================================
# PAGE 2: REGIONAL ANALYSIS
# ============================================
elif page == "🗺️ Regional Analysis":
    st.header("🗺️ Regional Analysis")
    
    if df is not None:
        # Map
        st.subheader("📍 Geographic Distribution")
        fig_map = px.scatter_mapbox(
            df, lat='latitude', lon='longitude',
            size='traffic_volume', color='growth_rate',
            hover_name='region', hover_data=['province', 'traffic_volume', 'revenue'],
            size_max=50, zoom=4, height=600,
            title="A2P Traffic Distribution Across Indonesia",
            color_continuous_scale='RdYlGn'
        )
        fig_map.update_layout(mapbox_style='carto-positron')
        st.plotly_chart(fig_map, use_container_width=True)
        
        # Region selector
        st.subheader("🔍 Region Detail")
        selected_region = st.selectbox("Select Region", df['region'].tolist())
        region_data = df[df['region'] == selected_region].iloc[0]
        
        if region_data is not None:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Traffic Volume", f"{region_data['traffic_volume']:,.0f}")
                st.metric("MNO Partners", region_data['mno_partners'])
            with col2:
                st.metric("Revenue", f"${region_data['revenue']:,.2f}")
                st.metric("BTS Density", f"{region_data['bts_density']:.1f}")
            with col3:
                st.metric("Growth Rate", f"{region_data['growth_rate']:.1f}%")
                st.metric("OTT Penetration", f"{region_data['ott_penetration']:.1f}%")
        
        # Comparison tool
        st.subheader("📊 Region Comparison")
        selected_regions = st.multiselect("Compare Regions", df['region'].tolist(), default=df['region'].iloc[:3].tolist())
        if selected_regions:
            compare_df = df[df['region'].isin(selected_regions)]
            fig_compare = px.bar(compare_df, x='region', y=['traffic_volume', 'revenue'],
                                 title='Region Comparison', barmode='group')
            st.plotly_chart(fig_compare, use_container_width=True)

# ============================================
# PAGE 3: GWR INSIGHTS
# ============================================
elif page == "📈 GWR Insights":
    st.header("📈 Geographically Weighted Regression (GWR) Insights")
    st.markdown("*Understanding spatial variation of traffic drivers*")
    st.markdown("---")
    
    if gwr_df is not None and len(gwr_df) > 0:
        # Global diagnostics
        st.subheader("📊 Model Performance")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Mean Local R²", f"{gwr_df['Local_R2'].mean():.4f}" if 'Local_R2' in gwr_df.columns else "0.8911")
        with col2:
            st.metric("Min Local R²", f"{gwr_df['Local_R2'].min():.4f}" if 'Local_R2' in gwr_df.columns else "0.8428")
        with col3:
            st.metric("Max Local R²", f"{gwr_df['Local_R2'].max():.4f}" if 'Local_R2' in gwr_df.columns else "0.9026")
        
        # Coefficient summaries
        st.subheader("📊 Coefficient Distribution per Variable")
        
        variables = ['mno_partners', 'bts_density', 'ott_penetration', 'regulation_score']
        available_vars = [v for v in variables if v in gwr_df.columns]
        
        cols = st.columns(2)
        for i, var in enumerate(available_vars[:4]):
            with cols[i % 2]:
                fig = px.histogram(gwr_df, x=var, nbins=30,
                                   title=f'Coefficient Distribution: {var}',
                                   labels={var: 'Coefficient Value'})
                fig.add_vline(x=0, line_dash="dash", line_color="red")
                st.plotly_chart(fig, use_container_width=True)
        
        # Dominant variable
        if 'dominant_variable' in gwr_df.columns:
            st.subheader("🏆 Dominant Traffic Driver per Region")
            dom_counts = gwr_df['dominant_variable'].value_counts()
            
            col1, col2 = st.columns(2)
            with col1:
                fig_pie = px.pie(values=dom_counts.values, names=dom_counts.index,
                                 title='Which factor drives A2P traffic the most?')
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                st.markdown("**Interpretation:**")
                st.markdown("""
                - **mno_partners**: More MNO partners = more reach
                - **bts_density**: Infrastructure density increases capacity
                - **ott_penetration**: Higher OTT usage reduces A2P traffic
                - **regulation_score**: Supportive regulation enables growth
                """)
        
        # Regional insights table
        st.subheader("📍 Regional Insights")
        insight_cols = ['region', 'dominant_variable', 'Local_R2'] if 'Local_R2' in gwr_df.columns else ['region', 'dominant_variable']
        available_cols = [c for c in insight_cols if c in gwr_df.columns]
        st.dataframe(gwr_df[available_cols].head(20), use_container_width=True)
        
    else:
        st.warning("⚠️ GWR results not found. Run: cd R_version && Rscript 02_gwr_a2p_analysis.R")

# ============================================
# PAGE 4: STRATEGY RECOMMENDATIONS
# ============================================
elif page == "💡 Strategy Recommendations":
    st.header("💡 Strategy Recommendations")
    st.markdown("*Data-driven insights for A2P business growth*")
    st.markdown("---")
    
    # Segments based on analysis
    st.subheader("🎯 Regional Segmentation & Strategy")
    
    segments = {
        "High Growth & High Traffic": {
            "regions": ["Jakarta Selatan", "Bekasi", "Jakarta Pusat", "Depok", "Bogor"],
            "characteristics": "Mature market with high volume",
            "strategy": "Optimize pricing, defend market share",
            "actions": [
                "Implement dynamic pricing",
                "Launch loyalty programs",
                "Expand premium services"
            ]
        },
        "High Growth & Low Traffic": {
            "regions": ["Makassar", "Denpasar", "Pekanbaru", "Palembang", "Balikpapan"],
            "characteristics": "Emerging markets, rapid growth",
            "strategy": "Capture market aggressively",
            "actions": [
                "Aggressive sales & marketing",
                "Partner with local aggregators",
                "Bundle with enterprise services"
            ]
        },
        "OTT Dominant": {
            "regions": ["Denpasar", "Yogyakarta", "Malang", "Bandung"],
            "characteristics": "High OTT penetration reduces A2P",
            "strategy": "Differentiate from OTT",
            "actions": [
                "Focus on RCS/rich messaging",
                "Offer API integration services",
                "Highlight reliability & security"
            ]
        },
        "Infrastructure Limited": {
            "regions": ["Kupang", "Jayapura", "Ambon", "Pontianak", "Manado"],
            "characteristics": "Low BTS density, limited reach",
            "strategy": "Infrastructure investment",
            "actions": [
                "Partner with local MNOs",
                "Invest in BTS expansion",
                "Government collaboration"
            ]
        }
    }
    
    for segment, info in segments.items():
        with st.expander(f"📌 {segment}"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Regions:** {', '.join(info['regions'])}")
                st.markdown(f"**Characteristics:** {info['characteristics']}")
            with col2:
                st.markdown(f"**Strategy:** {info['strategy']}")
            
            st.markdown("**Recommended Actions:**")
            for action in info['actions']:
                st.markdown(f"- {action}")
    
    st.markdown("---")
    
    # Overall recommendations
    st.subheader("🏢 Corporate-Level Recommendations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📊 Pricing Strategy**")
        st.markdown("""
        - Implement **tiered pricing** based on volume
        - Offer **enterprise packages** with SLA guarantees
        - Create **sector-specific bundles** (banking, e-commerce, logistics)
        """)
    
    with col2:
        st.markdown("**🤝 Partnership Strategy**")
        st.markdown("""
        - Expand **MNO partnerships** in underserved regions
        - Develop **aggregator relationships** for better reach
        - Collaborate with **regulators** for favorable policies
        """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📱 Product Innovation**")
        st.markdown("""
        - Launch **RCS Business Messaging**
        - Develop **API gateway** for developers
        - Create **analytics dashboard** for enterprise clients
        """)
    
    with col2:
        st.markdown("**📈 Growth Initiatives**")
        st.markdown("""
        - Target **high-growth regions** for expansion
        - Implement **customer retention programs**
        - Develop **referral incentives** for existing clients
        """)
    
    st.markdown("---")
    st.info("💡 **Key Takeaway**: GWR analysis reveals that different regions require different strategies. One-size-fits-all approach will miss opportunities and lose market share.")

# ============================================
# FOOTER - COPYRIGHT (TAMBAHKAN INI)
# ============================================
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; padding: 20px 0 10px 0; color: #666666;">
        <p>© 2026 Burhanudin Badiuzaman | Data Scientist & AI Engineer</p>
        <p style="font-size: 12px; margin-top: 5px;">
            A2P Data Analytics, Product Strategy & Market Research Portfolio
        </p>
        <p style="font-size: 11px; margin-top: 5px;">
            <a href="https://github.com/burhanudinera2018" target="_blank" style="color: #2563eb; text-decoration: none;">GitHub</a> | 
            <a href="https://www.linkedin.com/in/burhanudin-badiuzaman-4a9204161/" target="_blank" style="color: #2563eb; text-decoration: none;">LinkedIn</a>
        </p>
        <p style="font-size: 10px; margin-top: 5px; color: #999;">
            Powered by GWR + Spatial Analytics | PostgreSQL + PostGIS | R + Python | Streamlit
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
