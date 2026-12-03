Advanced Algorithmic Trading Terminal & Prediction Engine
A high-performance, integrated trading terminal system consisting of a Python Quantitative Prediction Engine and a dynamic Delphi (VCL) Desktop GUI Client. The system provides real-time algorithmic entry/exit signals by blending technical indicator momentum with dynamic, sector-relative fundamental valuations.

🏛️ System Architecture & Data Flow
The project utilizes a hybrid decoupled architecture, combining the quantitative processing speed of Python with the rapid native desktop rendering capabilities of Delphi.

Quant Processing: borsa.py downstreams historical asset records via yfinance, computes math arrays, performs dynamic sectoral filtering, runs a 5-year strategy simulation, and exports graphic/text telemetry assets.

Key Architectural Breakthroughs
1. Zero Look-Ahead Bias Backtesting
Unlike basic script implementations where backtest loops accidentally read current fundamental parameters (e.g., assessing historical performance using today's P/E ratio), this engine implements strict historical partitioning. Historical backtests run strictly on multi-indicator technical streams while blocking future fundamental noise, ensuring honest, mathematically sound performance metrics.

2. Flexible Dynamic Multi-Multiplier Valuation MatrixStatic values like "P/E above 14 is expensive" fail in modern growth markets. This architecture implements an elastic relative matrix:Sector-Relative P/E: Evaluates valuation bounds based on dynamic deviation multipliers from the sectorTrailingPE norm.Derived Dynamic EV/EBITDA Bounds: Automatically expands or restricts enterprise valuation ceilings ($15.5 \times$) and floors ($7.0 \times$) proportionately to the structural health and valuation profile of the target sector.Financial Shield Guard: Detects banking and insurance industry classifications and automatically bypasses the EBITDA logic channel where the metric is natively structurally distorted or undefined.

3. Technical Metrics Checked
Quantitative Technical Multipliers:
EMA Confluence Matrix: Short/Mid/Long-term dynamic cross-checks ($EMA_{20}$, $EMA_{50}$, $EMA_{200}$).
MACD Impulse Radar: Absolute bull/bear histogram crossovers and signal lines.
RSI Multi-Tier Inertia Tracking: Overbought ($\ge 70$), Oversold ($\le 30$), and structural neutral zones.
Bollinger Bands Saturation Matrix: Statistical asset price standard deviation channel extremes.
Volatility-Adjusted Stop-Loss: Calculated dynamically on asset price standard deviations using $2 \times \text{ATR}$ (Average True Range).
Mathematical Z-Score: Traces statistical variance magnitude trends away from the 50-day price mean.

Fundamental Valuation Anchors:
Trailing/Forward P/E Ratio vs.
Sector AverageEnterprise Value to EBITDA (EV/EBITDA)
Historical Peak Mapping (ATH & Distance to ATH %)
Dividend Yield Trailing Ledger
