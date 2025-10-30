"""
Part 5: Streamlit Web Application
Customer Feedback Analysis System

Features:
- Upload feedback data
- Display sentiment analysis
- Show text summaries
- Visualize insights with charts
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Page configuration
st.set_page_config(
    page_title="Customer Feedback Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2ca02c;
        font-weight: bold;
        margin-top: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .positive {
        color: #2ecc71;
        font-weight: bold;
    }
    .negative {
        color: #e74c3c;
        font-weight: bold;
    }
    .neutral {
        color: #95a5a6;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<p class="main-header">🤖 AI-Powered Customer Feedback Analysis</p>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/300x100/1f77b4/ffffff?text=Feedback+Analyzer", use_column_width=True)
    st.markdown("### 📌 Navigation")

    page = st.radio(
        "Select a section:",
        ["📊 Dashboard", "📤 Upload Data", "💬 Sentiment Analysis",
         "📝 Text Summarization", "📈 Predictive Insights", "ℹ️ About"]
    )

    st.markdown("---")
    st.markdown("### 📁 Data Status")

    # Check if data exists
    data_path = "../data/cleaned_customer_feedback.csv"
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
        st.success(f"✓ {len(df)} records loaded")
    else:
        st.warning("⚠️ No data loaded")
        df = None

# Helper functions
@st.cache_data
def load_data(file_path):
    """Load data from CSV"""
    try:
        df = pd.read_csv(file_path)
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

def create_sentiment_chart(df):
    """Create sentiment distribution pie chart"""
    sentiment_counts = df['sentiment'].value_counts()

    fig = go.Figure(data=[go.Pie(
        labels=sentiment_counts.index,
        values=sentiment_counts.values,
        hole=0.4,
        marker=dict(colors=['#2ecc71', '#e74c3c', '#95a5a6'])
    )])

    fig.update_layout(
        title="Sentiment Distribution",
        height=400,
        showlegend=True
    )

    return fig

def create_satisfaction_chart(df):
    """Create satisfaction score histogram"""
    fig = px.histogram(
        df,
        x='satisfaction_score',
        nbins=10,
        title="Satisfaction Score Distribution",
        labels={'satisfaction_score': 'Satisfaction Score', 'count': 'Frequency'},
        color_discrete_sequence=['#3498db']
    )

    fig.add_vline(
        x=df['satisfaction_score'].mean(),
        line_dash="dash",
        line_color="red",
        annotation_text=f"Mean: {df['satisfaction_score'].mean():.2f}"
    )

    fig.update_layout(height=400)

    return fig

def create_timeline_chart(df):
    """Create timeline of satisfaction"""
    if 'timestamp' not in df.columns:
        return None

    daily_metrics = df.groupby(df['timestamp'].dt.date).agg({
        'satisfaction_score': 'mean',
        'feedback_id': 'count'
    }).reset_index()

    daily_metrics.columns = ['date', 'avg_satisfaction', 'count']

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Scatter(
            x=daily_metrics['date'],
            y=daily_metrics['avg_satisfaction'],
            name="Avg Satisfaction",
            line=dict(color='#3498db', width=3)
        ),
        secondary_y=False
    )

    fig.add_trace(
        go.Bar(
            x=daily_metrics['date'],
            y=daily_metrics['count'],
            name="Feedback Count",
            marker=dict(color='#2ecc71', opacity=0.3)
        ),
        secondary_y=True
    )

    fig.update_xaxes(title_text="Date")
    fig.update_yaxes(title_text="Satisfaction Score", secondary_y=False)
    fig.update_yaxes(title_text="Feedback Count", secondary_y=True)

    fig.update_layout(
        title="Satisfaction Trend Over Time",
        height=400,
        hovermode='x unified'
    )

    return fig

def create_source_chart(df):
    """Create feedback source chart"""
    source_sentiment = pd.crosstab(df['source'], df['sentiment'], normalize='index') * 100

    fig = px.bar(
        source_sentiment,
        title="Sentiment by Feedback Source",
        labels={'value': 'Percentage (%)', 'source': 'Source'},
        color_discrete_map={'Positive': '#2ecc71', 'Negative': '#e74c3c', 'Neutral': '#95a5a6'},
        barmode='stack',
        height=400
    )

    return fig

# Page: Dashboard
if page == "📊 Dashboard":
    st.markdown('<p class="sub-header">Dashboard Overview</p>', unsafe_allow_html=True)

    if df is not None:
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="Total Feedback",
                value=f"{len(df):,}",
                delta=None
            )

        with col2:
            avg_satisfaction = df['satisfaction_score'].mean()
            st.metric(
                label="Avg Satisfaction",
                value=f"{avg_satisfaction:.2f}/10",
                delta=None
            )

        with col3:
            positive_pct = (df['sentiment'] == 'Positive').sum() / len(df) * 100
            st.metric(
                label="Positive Feedback",
                value=f"{positive_pct:.1f}%",
                delta=None
            )

        with col4:
            negative_pct = (df['sentiment'] == 'Negative').sum() / len(df) * 100
            st.metric(
                label="Negative Feedback",
                value=f"{negative_pct:.1f}%",
                delta=None
            )

        st.markdown("---")

        # Charts
        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(create_sentiment_chart(df), use_container_width=True)

        with col2:
            st.plotly_chart(create_satisfaction_chart(df), use_container_width=True)

        # Timeline
        if 'timestamp' in df.columns:
            st.plotly_chart(create_timeline_chart(df), use_container_width=True)

        # Source analysis
        st.plotly_chart(create_source_chart(df), use_container_width=True)

        # Recent feedback
        st.markdown('<p class="sub-header">Recent Feedback</p>', unsafe_allow_html=True)

        recent_df = df.sort_values('timestamp', ascending=False).head(10) if 'timestamp' in df.columns else df.head(10)

        for idx, row in recent_df.iterrows():
            sentiment_class = row['sentiment'].lower()
            st.markdown(f"""
            <div class="metric-card">
                <strong>Sentiment:</strong> <span class="{sentiment_class}">{row['sentiment']}</span><br>
                <strong>Score:</strong> {row['satisfaction_score']}/10<br>
                <strong>Feedback:</strong> {row['feedback_text'][:200]}...
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

    else:
        st.warning("⚠️ Please upload data to view the dashboard")

# Page: Upload Data
elif page == "📤 Upload Data":
    st.markdown('<p class="sub-header">Upload Feedback Data</p>', unsafe_allow_html=True)

    st.markdown("""
    Upload a CSV file containing customer feedback with the following columns:
    - `feedback_text`: The actual feedback text
    - `sentiment`: (Optional) Positive/Negative/Neutral
    - `satisfaction_score`: (Optional) 1-10 rating
    - `timestamp`: (Optional) Date/time of feedback
    """)

    uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])

    if uploaded_file is not None:
        try:
            new_df = pd.read_csv(uploaded_file)
            st.success(f"✓ Successfully loaded {len(new_df)} records")

            st.dataframe(new_df.head(10), use_container_width=True)

            # Save option
            if st.button("💾 Save to System"):
                new_df.to_csv("../data/uploaded_feedback.csv", index=False)
                st.success("✓ Data saved successfully!")

        except Exception as e:
            st.error(f"Error loading file: {e}")

# Page: Sentiment Analysis
elif page == "💬 Sentiment Analysis":
    st.markdown('<p class="sub-header">Sentiment Analysis</p>', unsafe_allow_html=True)

    if df is not None:
        # Sentiment breakdown
        col1, col2, col3 = st.columns(3)

        positive_count = (df['sentiment'] == 'Positive').sum()
        negative_count = (df['sentiment'] == 'Negative').sum()
        neutral_count = (df['sentiment'] == 'Neutral').sum()

        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3 class="positive">✓ Positive</h3>
                <h2>{positive_count}</h2>
                <p>{positive_count/len(df)*100:.1f}% of total</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3 class="negative">✗ Negative</h3>
                <h2>{negative_count}</h2>
                <p>{negative_count/len(df)*100:.1f}% of total</p>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3 class="neutral">- Neutral</h3>
                <h2>{neutral_count}</h2>
                <p>{neutral_count/len(df)*100:.1f}% of total</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # Filter by sentiment
        selected_sentiment = st.selectbox("Filter by sentiment:", ["All", "Positive", "Negative", "Neutral"])

        if selected_sentiment != "All":
            filtered_df = df[df['sentiment'] == selected_sentiment]
        else:
            filtered_df = df

        st.markdown(f"### Showing {len(filtered_df)} feedback entries")

        # Display filtered feedback
        for idx, row in filtered_df.head(20).iterrows():
            sentiment_class = row['sentiment'].lower()
            st.markdown(f"""
            <div class="metric-card">
                <strong>ID:</strong> {row['feedback_id']}<br>
                <strong>Sentiment:</strong> <span class="{sentiment_class}">{row['sentiment']}</span><br>
                <strong>Score:</strong> {row['satisfaction_score']}/10<br>
                <strong>Source:</strong> {row['source']}<br>
                <strong>Feedback:</strong> {row['feedback_text']}
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

    else:
        st.warning("⚠️ No data available for sentiment analysis")

# Page: Text Summarization
elif page == "📝 Text Summarization":
    st.markdown('<p class="sub-header">Text Summarization</p>', unsafe_allow_html=True)

    if df is not None:
        # Aggregate summaries by sentiment
        st.markdown("### Sentiment-Based Summaries")

        for sentiment in ['Positive', 'Negative', 'Neutral']:
            sentiment_df = df[df['sentiment'] == sentiment]

            if len(sentiment_df) > 0:
                st.markdown(f"#### {sentiment} Feedback ({len(sentiment_df)} entries)")

                # Sample feedback
                sample_texts = sentiment_df['feedback_text'].head(5).tolist()
                combined_text = " ".join(sample_texts)

                st.markdown(f"""
                <div class="metric-card">
                    <strong>Sample Summary:</strong><br>
                    {combined_text[:500]}...
                </div>
                """, unsafe_allow_html=True)

                # Most common words
                if 'processed_text' in sentiment_df.columns:
                    all_words = ' '.join(sentiment_df['processed_text'].dropna()).split()
                    from collections import Counter
                    common_words = Counter(all_words).most_common(10)

                    st.markdown("**Top Keywords:**")
                    st.write(", ".join([word for word, count in common_words]))

                st.markdown("---")

        # Individual feedback summarization
        st.markdown("### Individual Feedback Summary")

        feedback_idx = st.number_input(
            "Enter feedback index to summarize:",
            min_value=0,
            max_value=len(df)-1,
            value=0
        )

        selected_feedback = df.iloc[feedback_idx]

        st.markdown(f"""
        <div class="metric-card">
            <strong>Original Feedback:</strong><br>
            {selected_feedback['feedback_text']}<br><br>
            <strong>Sentiment:</strong> <span class="{selected_feedback['sentiment'].lower()}">{selected_feedback['sentiment']}</span><br>
            <strong>Satisfaction Score:</strong> {selected_feedback['satisfaction_score']}/10
        </div>
        """, unsafe_allow_html=True)

    else:
        st.warning("⚠️ No data available for summarization")

# Page: Predictive Insights
elif page == "📈 Predictive Insights":
    st.markdown('<p class="sub-header">Predictive Insights & Trends</p>', unsafe_allow_html=True)

    if df is not None:
        # Key insights
        st.markdown("### 🔍 Key Findings")

        # Recurring issues
        negative_df = df[df['sentiment'] == 'Negative']

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Top Issues")

            if 'processed_text' in negative_df.columns:
                all_words = ' '.join(negative_df['processed_text'].dropna()).split()
                from collections import Counter
                top_issues = Counter(all_words).most_common(10)

                issue_df = pd.DataFrame(top_issues, columns=['Issue', 'Count'])

                fig = px.bar(
                    issue_df,
                    x='Count',
                    y='Issue',
                    orientation='h',
                    title="Most Mentioned Issues",
                    color='Count',
                    color_continuous_scale='Reds'
                )

                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("#### Category Performance")

            if 'product_category' in df.columns:
                category_avg = df.groupby('product_category')['satisfaction_score'].mean().sort_values(ascending=False)

                fig = px.bar(
                    x=category_avg.index,
                    y=category_avg.values,
                    title="Average Satisfaction by Category",
                    labels={'x': 'Category', 'y': 'Avg Satisfaction'},
                    color=category_avg.values,
                    color_continuous_scale='RdYlGn'
                )

                st.plotly_chart(fig, use_container_width=True)

        # Trend prediction
        st.markdown("### 📊 Trend Analysis")

        if 'timestamp' in df.columns:
            daily_satisfaction = df.groupby(df['timestamp'].dt.date)['satisfaction_score'].mean()

            # Simple linear regression for trend
            from sklearn.linear_model import LinearRegression

            X = np.array(range(len(daily_satisfaction))).reshape(-1, 1)
            y = daily_satisfaction.values

            model = LinearRegression()
            model.fit(X, y)

            trend_coef = model.coef_[0]

            if trend_coef > 0.01:
                trend_emoji = "📈"
                trend_text = "IMPROVING"
                trend_color = "green"
            elif trend_coef < -0.01:
                trend_emoji = "📉"
                trend_text = "DECLINING"
                trend_color = "red"
            else:
                trend_emoji = "➡️"
                trend_text = "STABLE"
                trend_color = "gray"

            st.markdown(f"""
            <div class="metric-card">
                <h3>{trend_emoji} Trend: <span style="color: {trend_color};">{trend_text}</span></h3>
                <p>Change rate: {trend_coef:.4f} points per day</p>
                <p>Current average: {daily_satisfaction.iloc[-7:].mean():.2f}/10</p>
                <p>Predicted next month: {model.predict([[len(daily_satisfaction) + 30]])[0]:.2f}/10</p>
            </div>
            """, unsafe_allow_html=True)

        # Recommendations
        st.markdown("### 💡 Recommendations")

        st.markdown("""
        <div class="metric-card">
            <ol>
                <li><strong>Address Quality Issues:</strong> Most frequently mentioned in negative feedback</li>
                <li><strong>Improve Response Time:</strong> Customer service delays are a recurring complaint</li>
                <li><strong>Enhance Product Reliability:</strong> Focus on durability and performance</li>
                <li><strong>Monitor Satisfaction Weekly:</strong> Enable early intervention for declining trends</li>
                <li><strong>Leverage Positive Feedback:</strong> Identify and replicate success factors</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.warning("⚠️ No data available for predictive insights")

# Page: About
elif page == "ℹ️ About":
    st.markdown('<p class="sub-header">About This Application</p>', unsafe_allow_html=True)

    st.markdown("""
    ## 🤖 AI-Powered Customer Feedback Analysis System

    This application uses advanced AI and machine learning techniques to analyze customer feedback
    and provide actionable insights.

    ### 🎯 Features

    1. **Sentiment Analysis**
       - BERT-based classification (Positive/Negative/Neutral)
       - High accuracy sentiment detection
       - Real-time analysis

    2. **Text Summarization**
       - Abstractive summarization using T5
       - Extractive summarization using TF-IDF
       - Aggregated insights by sentiment

    3. **Predictive Insights**
       - Trend forecasting using Prophet and ARIMA
       - Recurring issue identification
       - Satisfaction score prediction

    4. **Interactive Visualizations**
       - Real-time charts and graphs
       - Sentiment distribution
       - Timeline analysis

    ### 🛠️ Technologies Used

    - **Frontend:** Streamlit
    - **ML Models:** BERT, T5, Prophet
    - **Data Processing:** Pandas, NumPy
    - **Visualization:** Plotly, Matplotlib, Seaborn

    ### 📊 Assignment Components

    - ✅ Part 1: Data Preprocessing
    - ✅ Part 2: Sentiment Classification (BERT)
    - ✅ Part 3: Text Summarization (T5/TF-IDF)
    - ✅ Part 4: Predictive Insights (Prophet/ARIMA)
    - ✅ Part 5: Web Application Deployment

    ### 👨‍💻 Developer

    Created as part of AI Customer Feedback Analysis Assignment

    ---

    **Version:** 1.0.0
    **Last Updated:** 2024
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>© 2024 Customer Feedback Analysis System | Powered by AI</p>
</div>
""", unsafe_allow_html=True)
