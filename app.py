import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Dashboard Window Setup
st.set_page_config(
    page_title="Enterprise Market Insights", 
    page_icon="📊", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Global Corporate Styling
st.markdown("""
    <style>
    .main-title { font-size:36px !important; font-weight: 700 !important; color: #1E3A8A; margin-bottom: 2px; }
    .sub-title { font-size:15px !important; color: #4B5563; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<p class="main-title">📈 Executive Retail Sales Analytics Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Live Marketplace Processing Platform mapped directly with Production Kaggle Engine Pipeline Context.</p>', unsafe_allow_html=True)
st.markdown("---")

# 2. Data Ingestion Engine
@st.cache_data
def load_and_standardize_data():
    raw_df = pd.read_csv("data/retail_sales.csv")
    raw_df.columns = raw_df.columns.str.strip()
    
    rename_dict = {}
    for col in raw_df.columns:
        col_clean = col.lower()
        if 'id' in col_clean: rename_dict[col] = 'Order ID'
        elif 'date' in col_clean: rename_dict[col] = 'Date'
        elif 'cat' in col_clean: rename_dict[col] = 'Product Category'
        elif 'prod' in col_clean: rename_dict[col] = 'Product Name'
        elif 'quant' in col_clean or 'qty' in col_clean: rename_dict[col] = 'Quantity'
        elif 'unit' in col_clean: rename_dict[col] = 'Price per Unit'
        elif 'total' in col_clean or 'price' in col_clean or 'amount' in col_clean:
            if 'unit' not in col_clean: rename_dict[col] = 'Total Amount'
        elif 'region' in col_clean: rename_dict[col] = 'Region'
        elif 'pay' in col_clean: rename_dict[col] = 'Payment Method'
            
    processed_df = raw_df.rename(columns=rename_dict)
    
    expected_cols = ['Order ID', 'Date', 'Product Category', 'Product Name', 'Quantity', 'Price per Unit', 'Total Amount', 'Region', 'Payment Method']
    if len(processed_df.columns) == len(expected_cols):
        processed_df.columns = expected_cols

    processed_df['Date'] = pd.to_datetime(processed_df['Date'], format='mixed')
    processed_df['Month'] = processed_df['Date'].dt.strftime('%Y-%m')
    processed_df['Total Amount'] = pd.to_numeric(processed_df['Total Amount'], errors='coerce').fillna(0)
    processed_df['Quantity'] = pd.to_numeric(processed_df['Quantity'], errors='coerce').fillna(0)
    
    return processed_df

try:
    df = load_and_standardize_data()

    # 3. Sidebar Form with Submit Button
    st.sidebar.markdown("### 🎛️ Analytics Controller")
    
    with st.sidebar.form(key='filter_form'):
        st.markdown("Select enterprise parameters:")
        
        selected_categories = st.multiselect(
            "Product Categories Suite:",
            options=sorted(df["Product Category"].unique()),
            default=df["Product Category"].unique()
        )
        
        selected_regions = st.multiselect(
            "Geographic Marketplace Area:",
            options=sorted(df["Region"].unique()) if 'Region' in df.columns else ['Global'],
            default=df["Region"].unique() if 'Region' in df.columns else ['Global']
        )
        
        selected_payments = st.multiselect(
            "Customer Transaction Method:",
            options=sorted(df["Payment Method"].unique()) if 'Payment Method' in df.columns else [],
            default=df["Payment Method"].unique() if 'Payment Method' in df.columns else []
        )
        
        # Submit Button
        submit_button = st.form_submit_button(label='🚀 Apply Filters', use_container_width=True)

    # 4. FIXED LOGIC: Strict evaluation logic. If user clears the filters, it queries nothing (Returns Empty/Zero Layout)
    query_mask = (df["Product Category"].isin(selected_categories))
    if 'Region' in df.columns:
        query_mask &= (df["Region"].isin(selected_regions))
    if 'Payment Method' in df.columns:
        query_mask &= (df["Payment Method"].isin(selected_payments))
        
    filtered_df = df[query_mask]

    # 5. Enterprise KPI Executive Metrics Layout (Handles zero rows gracefully)
    gross_revenue = filtered_df["Total Amount"].sum()
    volume_sold = int(filtered_df["Quantity"].sum())
    avg_ticket_size = filtered_df["Total Amount"].mean() if len(filtered_df) > 0 else 0
    sku_count = filtered_df["Product Name"].nunique() if ("Product Name" in filtered_df.columns and len(filtered_df) > 0) else 0

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1: st.metric(label="💰 Gross Revenue", value=f"${gross_revenue:,.2f}")
    with kpi2: st.metric(label="📦 Volume Dispatched", value=f"{volume_sold:,} Units")
    with kpi3: st.metric(label="🎫 Ticket Volume Value", value=f"${avg_ticket_size:,.2f}")
    with kpi4: st.metric(label="🏷️ Active SKUs Count", value=f"{sku_count:,}")

    st.markdown("---")

    # 6. Core Corporate Visualizations Architecture Matrix
    if len(filtered_df) == 0:
        st.info("ℹ️ Filters cleared or no matching rows found. KPI metrics evaluating at absolute zero dashboard view state.")
    else:
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            st.markdown("#### 📈 Timeline Macro Sales Volume Trend")
            timeline_data = filtered_df.groupby("Month")["Total Amount"].sum().reset_index().sort_values(by="Month")
            fig_timeline = px.line(timeline_data, x="Month", y="Total Amount", markers=True,
                                   labels={"Total Amount": "Sales Revenue ($)", "Month": "Fiscal Month"})
            fig_timeline.update_traces(line_color="#1E3A8A", line_width=3, marker=dict(size=8, color="#F59E0B"))
            fig_timeline.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_timeline, use_container_width=True)

        with col_chart2:
            st.markdown("#### 📊 Vertical Share Contribution (Product Categories Summary)")
            cat_performance = filtered_df.groupby("Product Category")["Total Amount"].sum().reset_index().sort_values(by="Total Amount", ascending=True)
            fig_category = px.bar(cat_performance, x="Total Amount", y="Product Category", orientation='h',
                                  labels={"Total Amount": "Revenue ($)", "Product Category": "Vertical Columns"})
            fig_category.update_traces(marker_color="#3B82F6", opacity=0.90)
            fig_category.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_category, use_container_width=True)

        # 7. Granular Product Name and Payment Profiling Analytics Grid
        st.markdown("---")
        col_chart3, col_chart4 = st.columns(2)

        with col_chart3:
            st.markdown("#### 🏆 Top 5 Specific Selling Item Models")
            if "Product Name" in filtered_df.columns:
                top_skus = filtered_df.groupby("Product Name")["Total Amount"].sum().reset_index().sort_values(by="Total Amount", ascending=False).head(5)
                fig_skus = px.bar(top_skus, x="Total Amount", y="Product Name", orientation='h', color="Product Name",
                                  labels={"Total Amount": "Revenue Line ($)", "Product Name": "Items SKU"},
                                  color_discrete_sequence=px.colors.qualitative.Dark24)
                fig_skus.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_skus, use_container_width=True)

        with col_chart4:
            st.markdown("#### 🥧 Regional Market Share Percentage")
            if "Region" in filtered_df.columns:
                regional_data = filtered_df.groupby("Region")["Total Amount"].sum().reset_index()
                # FIXED: Fully closed the truncated Plotly Pie chart configuration sequence
                fig_region = px.pie(regional_data, values="Total Amount", names="Region", hole=0.4,
                                    color_discrete_sequence=px.colors.sequential.YlGnBu_r)
                fig_region.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_region, use_container_width=True)

    # 8. Enterprise Ledger Component Grid Data
    st.markdown("---")
    header_left, action_right = st.columns(2)
    with header_left:
        st.markdown("#### 📋 Core Ledger Audit Data Grid")
    with action_right:
        csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Filtered CSV",
            data=csv_bytes,
            file_name='kaggle_marketplace_filtered_report.csv',
            mime='text/csv',
            use_container_width=True
        )
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

except FileNotFoundError:
    st.error("⚠️ Data Pipeline Disconnected: Please check if 'data/retail_sales.csv' exists and is named correctly.")
except Exception as global_error:
    st.error(f"⚠️ Structural Processing Error Encountered: {str(global_error)}")