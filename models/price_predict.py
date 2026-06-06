# price_predict.py  — Price Prediction using Facebook Prophet
import pandas as pd
import plotly.graph_objects as go

def predict_price(history):
    """
    Takes price history list: [{date, price}, ...]
    Returns: (plotly_chart, advice_string)
    """
    if len(history) < 7:
        msg = f"⚠️ Only {len(history)} days of data collected so far. Need at least 7 days to predict. Keep using the app daily!"
        return None, msg

    try:
        from prophet import Prophet

        # Prophet needs columns named 'ds' (date) and 'y' (the value)
        df = pd.DataFrame(history)
        df = df.rename(columns={'date': 'ds', 'price': 'y'})
        df['ds'] = pd.to_datetime(df['ds'])
        df = df.sort_values('ds').reset_index(drop=True)

        # Remove outliers (prices 3x above or below average)
        avg = df['y'].mean()
        df = df[(df['y'] > avg * 0.3) & (df['y'] < avg * 3)]

        # Train Prophet model
        m = Prophet(
            weekly_seasonality=True,
            daily_seasonality=False,
            yearly_seasonality=False,
            changepoint_prior_scale=0.05  # how flexible the trend is
        )
        m.fit(df)

        # Predict next 14 days
        future   = m.make_future_dataframe(periods=14)
        forecast = m.predict(future)

        # Get current and predicted prices
        current_price    = df['y'].iloc[-1]
        predicted_7days  = forecast['yhat'].iloc[-7]
        predicted_14days = forecast['yhat'].iloc[-1]

        # Generate advice
        diff_14 = predicted_14days - current_price
        pct_change = (diff_14 / current_price) * 100

        if pct_change < -5:
            advice = f"⏳ WAIT — Price predicted to DROP by ₹{abs(int(diff_14))} ({abs(pct_change):.1f}%) in 2 weeks. Don't buy yet!"
        elif pct_change > 5:
            advice = f"🚀 BUY NOW — Price may RISE by ₹{int(diff_14)} ({pct_change:.1f}%) in 2 weeks. Good time to buy!"
        else:
            advice = f"✅ Price is STABLE (±{abs(pct_change):.1f}%). No urgency — buy whenever convenient."

        # ── Build the chart ──
        fig = go.Figure()

        # Actual prices (solid teal line)
        fig.add_trace(go.Scatter(
            x=df['ds'], y=df['y'],
            name='Actual Price',
            line=dict(color='#4ECDC4', width=3),
            mode='lines+markers',
            marker=dict(size=6)
        ))

        # Prediction (dashed orange line)
        pred_dates  = forecast['ds'].tail(14)
        pred_values = forecast['yhat'].tail(14)
        pred_upper  = forecast['yhat_upper'].tail(14)
        pred_lower  = forecast['yhat_lower'].tail(14)

        fig.add_trace(go.Scatter(
            x=pred_dates, y=pred_values,
            name='Predicted Price',
            line=dict(color='#FF6B35', dash='dash', width=2)
        ))

        # Shaded confidence band
        fig.add_trace(go.Scatter(
            x=list(pred_dates) + list(pred_dates[::-1]),
            y=list(pred_upper) + list(pred_lower[::-1]),
            fill='toself',
            fillcolor='rgba(255,107,53,0.15)',
            line=dict(color='rgba(255,255,255,0)'),
            name='Prediction Range'
        ))

        fig.update_layout(
            title=f'Price History & 14-Day Prediction',
            xaxis_title='Date',
            yaxis_title='Price (₹)',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(15,15,25,1)',
            font=dict(color='white', size=13),
            legend=dict(bgcolor='rgba(0,0,0,0.5)'),
            hovermode='x unified'
        )

        return fig, advice

    except ImportError:
        return None, "Prophet not installed. Run: pip install prophet"
    except Exception as e:
        return None, f"Prediction error: {str(e)}"