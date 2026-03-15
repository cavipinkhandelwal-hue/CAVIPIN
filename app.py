"""
Elliott Wave Analyzer Pro — Mobile Web App
==========================================
Streamlit-based mobile-friendly version.
Deploy free on Streamlit Cloud → access from any phone/tablet.

Run locally:  streamlit run app.py
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# ═══════════════════════════════════════════════════════
#                   PAGE CONFIG
# ═══════════════════════════════════════════════════════
st.set_page_config(
    page_title="Elliott Wave Analyzer Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"About": "Elliott Wave Analyzer Pro — Live Market Intelligence"}
)

# ═══════════════════════════════════════════════════════
#               MOBILE CSS
# ═══════════════════════════════════════════════════════
st.markdown("""
<style>
  /* ── Global dark theme ── */
  .stApp { background:#0d1117; color:#e6edf3; }
  .block-container { padding-top:0.5rem !important; padding-bottom:1rem !important; }

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab-list"] {
    gap:2px; background:#161b22; border-radius:8px; padding:3px;
    overflow-x:auto; flex-wrap:nowrap; white-space:nowrap;
  }
  .stTabs [data-baseweb="tab"] {
    background:#1c2128; color:#8b949e; border-radius:6px;
    padding:6px 12px; font-size:13px; font-weight:600; white-space:nowrap;
  }
  .stTabs [aria-selected="true"] {
    background:#f0b429 !important; color:#000 !important;
  }

  /* ── Cards ── */
  .card {
    background:#161b22; border:1px solid #30363d; border-radius:10px;
    padding:14px 16px; margin-bottom:10px;
  }
  .card-title {
    font-size:11px; color:#8b949e; text-transform:uppercase;
    letter-spacing:1px; margin-bottom:6px;
  }

  /* ── Signal badges ── */
  .signal-badge {
    display:inline-block; padding:8px 20px; border-radius:20px;
    font-size:18px; font-weight:800; letter-spacing:1px;
  }

  /* ── Metric tiles ── */
  .metric-tile {
    background:#161b22; border:1px solid #30363d; border-radius:8px;
    padding:10px; text-align:center;
  }
  .metric-label { font-size:10px; color:#8b949e; text-transform:uppercase; }
  .metric-value { font-size:16px; font-weight:700; color:#e6edf3; }

  /* ── Mobile: hide sidebar toggle on small screens ── */
  @media (max-width: 768px) {
    .block-container { padding:0.3rem 0.5rem !important; }
    .stTabs [data-baseweb="tab"] { padding:5px 8px; font-size:11px; }
  }

  /* ── Scrollable table ── */
  .watchlist-table { overflow-x:auto; }

  /* ── Selectbox, slider dark ── */
  .stSelectbox > div, .stSlider > div { background:#161b22 !important; }

  /* ── Buttons ── */
  .stButton > button {
    width:100%; background:#f0b429; color:#000;
    font-weight:700; border:none; border-radius:8px;
    padding:10px; font-size:15px;
  }
  .stButton > button:hover { background:#d4a017; }

  /* ── Progress bar ── */
  .stProgress > div > div { background:#f0b429; }

  /* ── Expander ── */
  .streamlit-expanderHeader {
    background:#161b22 !important; border-radius:8px; color:#e6edf3 !important;
  }

  /* ── Hindi text ── */
  .hindi-card {
    background:#0f1923; border-left:4px solid #f0b429; border-radius:8px;
    padding:14px; margin:6px 0; font-family:'Noto Sans Devanagari',sans-serif;
    font-size:14px; line-height:1.7;
  }

  /* ── Wave badge ── */
  .wave-badge {
    display:inline-block; background:#f0b42933; border:1px solid #f0b429;
    color:#f0b429; border-radius:6px; padding:4px 12px;
    font-size:20px; font-weight:800;
  }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════
#                   ASSET CATALOG
# ═══════════════════════════════════════════════════════
ASSETS = {
    "Indian Indices": {
        "NIFTY 50":"^NSEI","SENSEX":"^BSESN","NIFTY BANK":"^NSEBANK",
        "NIFTY IT":"^CNXIT","NIFTY MIDCAP 50":"^NSEMDCP50",
        "NIFTY PHARMA":"^CNXPHARMA","NIFTY AUTO":"^CNXAUTO","NIFTY FMCG":"^CNXFMCG",
    },
    "Indian Stocks (NSE)": {
        "Reliance Industries":"RELIANCE.NS","TCS":"TCS.NS","Infosys":"INFY.NS",
        "HDFC Bank":"HDFCBANK.NS","ICICI Bank":"ICICIBANK.NS","Wipro":"WIPRO.NS",
        "HCL Technologies":"HCLTECH.NS","Bajaj Finance":"BAJFINANCE.NS",
        "Maruti Suzuki":"MARUTI.NS","Tata Motors":"TATAMOTORS.NS",
        "Sun Pharma":"SUNPHARMA.NS","Kotak Bank":"KOTAKBANK.NS",
        "Axis Bank":"AXISBANK.NS","Hindustan Unilever":"HINDUNILVR.NS",
        "State Bank India":"SBIN.NS","Tata Steel":"TATASTEEL.NS",
        "Adani Ports":"ADANIPORTS.NS","Asian Paints":"ASIANPAINT.NS",
        "L&T":"LT.NS","ITC":"ITC.NS","Titan Company":"TITAN.NS",
        "Nestle India":"NESTLEIND.NS","Cipla":"CIPLA.NS","BPCL":"BPCL.NS",
        "Vodafone Idea":"IDEA.NS","Zomato":"ZOMATO.NS","Paytm":"PAYTM.NS",
    },
    "US Stocks (NYSE/NASDAQ)": {
        "Apple":"AAPL","Microsoft":"MSFT","NVIDIA":"NVDA",
        "Alphabet (Google)":"GOOGL","Amazon":"AMZN","Meta":"META",
        "Tesla":"TSLA","JPMorgan":"JPM","Visa":"V","Netflix":"NFLX",
        "AMD":"AMD","Intel":"INTC","Boeing":"BA",
    },
    "Global Indices": {
        "S&P 500 (USA)":"^GSPC","NASDAQ 100 (USA)":"^NDX","DOW JONES":"^DJI",
        "DAX 40 (Germany)":"^GDAXI","FTSE 100 (UK)":"^FTSE",
        "Nikkei 225 (Japan)":"^N225","Hang Seng (HK)":"^HSI",
        "Shanghai Comp.":"000001.SS","ASX 200 (Australia)":"^AXJO",
    },
    "Commodities": {
        "Crude Oil (WTI)":"CL=F","Brent Crude":"BZ=F",
        "Natural Gas":"NG=F","Corn":"ZC=F","Wheat":"ZW=F",
    },
    "Metals": {
        "Gold":"GC=F","Silver":"SI=F","Platinum":"PL=F","Copper":"HG=F",
    },
    "Forex": {
        "USD/INR":"USDINR=X","EUR/USD":"EURUSD=X","GBP/USD":"GBPUSD=X",
        "USD/JPY":"JPY=X","AUD/USD":"AUDUSD=X",
    },
    "Crypto": {
        "Bitcoin (BTC)":"BTC-USD","Ethereum (ETH)":"ETH-USD",
        "Solana (SOL)":"SOL-USD","BNB":"BNB-USD",
    },
}

TIMEFRAMES = {
    "1 Hour":  ("1h",  "60d"),
    "4 Hours": ("4h",  "60d"),
    "Daily":   ("1d",  "2y"),
    "Weekly":  ("1wk", "5y"),
    "Monthly": ("1mo", "10y"),
}

WATCHLIST_DEFAULT = [
    ("NIFTY 50","^NSEI"),("SENSEX","^BSESN"),
    ("Reliance","RELIANCE.NS"),("TCS","TCS.NS"),
    ("HDFC Bank","HDFCBANK.NS"),("S&P 500","^GSPC"),
    ("NASDAQ","^NDX"),("Apple","AAPL"),("NVDA","NVDA"),
    ("Gold","GC=F"),("Crude Oil","CL=F"),("Bitcoin","BTC-USD"),
    ("USD/INR","USDINR=X"),("Nikkei","^N225"),
]

# ═══════════════════════════════════════════════════════
#              ELLIOTT WAVE ENGINE
# ═══════════════════════════════════════════════════════
class ElliottWaveEngine:
    def __init__(self, df, sensitivity=3.0):
        self.df           = df.copy()
        self.sensitivity  = sensitivity
        self.closes       = df["Close"].values
        self.highs        = df["High"].values
        self.lows         = df["Low"].values
        self.dates        = df.index
        self.pivots       = []
        self.wave_count   = []
        self.current_wave = "?"
        self.fib_levels   = {}
        self.prediction   = {}

    def find_pivots(self):
        prices    = self.closes
        pct       = self.sensitivity / 100.0
        pivots    = []
        direction = None
        last_val  = prices[0]
        last_idx  = 0
        for i in range(1, len(prices)):
            p = prices[i]
            if direction is None:
                if   p >= last_val*(1+pct): direction="up"; last_val=p; last_idx=i
                elif p <= last_val*(1-pct): direction="dn"; last_val=p; last_idx=i
            elif direction == "up":
                if p > last_val: last_val=p; last_idx=i
                elif p <= last_val*(1-pct):
                    pivots.append((last_idx,last_val,"H")); direction="dn"; last_val=p; last_idx=i
            else:
                if p < last_val: last_val=p; last_idx=i
                elif p >= last_val*(1+pct):
                    pivots.append((last_idx,last_val,"L")); direction="up"; last_val=p; last_idx=i
        if   direction=="up": pivots.append((last_idx,last_val,"H"))
        elif direction=="dn": pivots.append((last_idx,last_val,"L"))
        self.pivots = pivots
        return pivots

    def identify_waves(self):
        if len(self.pivots) < 5: return []
        pvts=self.pivots; best_match=None; best_score=0
        for start in range(max(0,len(pvts)-14), len(pvts)-4):
            result = self._check_impulse(pvts, start)
            if result and result["score"] > best_score:
                best_score=result["score"]; best_match=result
        if best_match:
            self.wave_count=best_match["waves"]; self.current_wave=best_match["next_wave"]
        else:
            result=self._check_corrective(pvts)
            if result:
                self.wave_count=result["waves"]; self.current_wave=result["next_wave"]
        return self.wave_count

    def _check_impulse(self, pvts, start):
        if start+4 >= len(pvts): return None
        p = pvts[start:start+7]
        if len(p) < 5: return None
        try:
            w0,w1,w2,w3,w4 = p[0][1],p[1][1],p[2][1],p[3][1],p[4][1]
            bullish=w1>w0; score=0; labels=[]
            if bullish:
                if not (w1>w0): return None
                len1=w1-w0
                if len1==0: return None
                if not (w2<w1 and w2>w0): return None
                ret2=(w1-w2)/len1
                if 0.236<=ret2<=0.786: score+=2
                if not (w3>w1): return None
                len3=w3-w2
                if len3>=len1: score+=2
                if w4<w3 and w4>w2:
                    ret4=(w3-w4)/len3
                    if 0.236<=ret4<=0.618: score+=2
                labels=["1","2","3","4"]; next_w="5"
                if len(p)>=6:
                    w5=p[5][1]
                    if w5>w4:
                        if abs((w5-w4)-len1)/max(len1,1)<0.4: score+=1
                        labels.append("5"); next_w="A"
            else:
                if not (w1<w0): return None
                len1=w0-w1
                if len1==0: return None
                if not (w2>w1 and w2<w0): return None
                ret2=(w2-w1)/len1
                if 0.236<=ret2<=0.786: score+=2
                if not (w3<w1): return None
                len3=w2-w3
                if len3>=len1: score+=2
                if w4>w3 and w4<w2:
                    ret4=(w4-w3)/len3
                    if 0.236<=ret4<=0.618: score+=2
                labels=["1","2","3","4"]; next_w="5"
                if len(p)>=6:
                    w5=p[5][1]
                    if w5<w4:
                        labels.append("5"); next_w="A"
            if score<2: return None
            waves=[]
            for i,lbl in enumerate(labels):
                if i+1<len(p):
                    waves.append({"label":lbl,"start_idx":p[i][0],"end_idx":p[i+1][0],
                                  "start_val":p[i][1],"end_val":p[i+1][1],"type":"impulse"})
            return {"waves":waves,"score":score,"next_wave":next_w}
        except (IndexError,ZeroDivisionError): return None

    def _check_corrective(self, pvts):
        if len(pvts)<4: return None
        p=pvts[-4:]
        try:
            waves=[
                {"label":"A","start_idx":p[0][0],"end_idx":p[1][0],"start_val":p[0][1],"end_val":p[1][1],"type":"corrective"},
                {"label":"B","start_idx":p[1][0],"end_idx":p[2][0],"start_val":p[1][1],"end_val":p[2][1],"type":"corrective"},
                {"label":"C","start_idx":p[2][0],"end_idx":p[3][0],"start_val":p[2][1],"end_val":p[3][1],"type":"corrective"},
            ]
            return {"waves":waves,"next_wave":"1"}
        except IndexError: return None

    def calculate_fibonacci_levels(self):
        if not self.pivots: return {}
        recent = self.pivots[-min(12,len(self.pivots)):]
        high=max(p[1] for p in recent); low=min(p[1] for p in recent)
        diff=high-low
        if diff==0: return {}
        self.fib_levels={
            "Support": {
                "23.6%": high-diff*0.236, "38.2%": high-diff*0.382,
                "50.0%": high-diff*0.500, "61.8%": high-diff*0.618,
                "78.6%": high-diff*0.786,
            },
            "Targets": {
                "100%":   low+diff*1.000, "127.2%": low+diff*1.272,
                "161.8%": low+diff*1.618, "200%":   low+diff*2.000,
                "261.8%": low+diff*2.618,
            },
        }
        return self.fib_levels

    def predict_next_move(self):
        if not self.pivots or len(self.pivots)<3: return {}
        last=self.pivots[-1]; prev=self.pivots[-2]
        price=self.closes[-1]; wsize=abs(last[1]-prev[1]); pred={}
        w=self.current_wave
        if w in ("1","3","5","?"):
            pred["Trend Bias"]            = ("📈 BULLISH — Wave continuation upward","#3fb950")
            pred["Primary Target (61.8%)"]= (f"{price+wsize*0.618:,.2f}","#f0b429")
            pred["Extended Target (100%)"]= (f"{price+wsize*1.000:,.2f}","#f0b429")
            pred["Major Target (161.8%)"] = (f"{price+wsize*1.618:,.2f}","#f0b429")
            pred["Key Support"]           = (f"{price-wsize*0.382:,.2f}","#58a6ff")
            pred["Stop Loss Zone"]        = (f"{price-wsize*0.618:,.2f}","#f85149")
        elif w in ("2","4"):
            pred["Trend Bias"]            = ("📉 CORRECTIVE — Pullback in progress","#ff7b72")
            pred["Correction Target 1"]   = (f"{price-wsize*0.382:,.2f}","#f0b429")
            pred["Correction Target 2"]   = (f"{price-wsize*0.618:,.2f}","#f0b429")
            pred["Support Zone"]          = (f"{price-wsize*0.786:,.2f}","#58a6ff")
            pred["Resumption Level"]      = (f"{price+wsize*0.382:,.2f}","#3fb950")
        elif w=="A":
            pred["Trend Bias"]   = ("🔴 A WAVE DOWN — Start of correction","#f85149")
            pred["A Wave Target"]= (f"{price-wsize*1.000:,.2f}","#f0b429")
            pred["B Bounce Exp"] = (f"{price+wsize*0.618:,.2f}","#58a6ff")
        elif w=="B":
            pred["Trend Bias"]      = ("🟡 B WAVE BOUNCE — C Wave risk ahead","#ff7b72")
            pred["B Target"]        = (f"{price+wsize*0.618:,.2f}","#f0b429")
            pred["C Wave Risk"]     = (f"{price-wsize*1.000:,.2f}","#f85149")
        elif w=="C":
            pred["Trend Bias"]   = ("🔴 C WAVE DOWN — Possible bottom soon","#f85149")
            pred["C Wave Target"]= (f"{price-wsize*1.000:,.2f}","#f0b429")
            pred["Reversal Zone"]= (f"{price-wsize*1.618:,.2f}","#3fb950")
        self.prediction=pred
        return pred

    def calculate_indicators(self):
        cl=pd.Series(self.closes); ind={}
        d=cl.diff(); gain=d.clip(lower=0).rolling(14).mean()
        loss=(-d.clip(upper=0)).rolling(14).mean()
        rs=gain/loss.replace(0,np.nan)
        rsi=100-(100/(1+rs))
        ind["rsi"]=rsi.values; ind["rsi_current"]=float(rsi.iloc[-1]) if not np.isnan(rsi.iloc[-1]) else 50.0
        e12=cl.ewm(span=12).mean(); e26=cl.ewm(span=26).mean()
        macd_line=e12-e26; signal_line=macd_line.ewm(span=9).mean()
        ind["macd"]=macd_line.values; ind["macd_signal"]=signal_line.values
        ind["macd_hist"]=(macd_line-signal_line).values
        ind["macd_current"]=float(macd_line.iloc[-1]); ind["signal_current"]=float(signal_line.iloc[-1])
        ind["ema10"]=cl.ewm(span=10).mean().values; ind["ema20"]=cl.ewm(span=20).mean().values
        ind["ema50"]=cl.ewm(span=50).mean().values; ind["ema100"]=cl.ewm(span=100).mean().values
        ind["ema200"]=cl.ewm(span=200).mean().values
        ind["dma50"]=cl.rolling(50).mean().values; ind["dma100"]=cl.rolling(100).mean().values
        ind["dma200"]=cl.rolling(200).mean().values
        sma20=cl.rolling(20).mean(); std20=cl.rolling(20).std()
        ind["bb_up"]=(sma20+2*std20).values; ind["bb_low"]=(sma20-2*std20).values; ind["bb_mid"]=sma20.values
        if "Volume" in self.df.columns:
            vol=self.df["Volume"].values.astype(float)
            ind["volume"]=vol; ind["volume_ma"]=pd.Series(vol).rolling(20).mean().values
        return ind

    def psychology_reading(self, ind):
        rsi=ind.get("rsi_current",50); macd=ind.get("macd_current",0)
        macd_sig=ind.get("signal_current",0); price=self.closes[-1]
        ema20=ind.get("ema20",[price])[-1]; ema50=ind.get("ema50",[price])[-1]
        out={}
        if   rsi>=75: out["RSI Reading"]=(f"🔴 EXTREME GREED / OVERBOUGHT ({rsi:.1f})","#f85149")
        elif rsi>=65: out["RSI Reading"]=(f"🟢 BULLISH MOMENTUM ({rsi:.1f})","#3fb950")
        elif rsi<=25: out["RSI Reading"]=(f"🟢 EXTREME FEAR / OVERSOLD ({rsi:.1f})","#3fb950")
        elif rsi<=35: out["RSI Reading"]=(f"🔴 BEARISH PRESSURE ({rsi:.1f})","#f85149")
        else:         out["RSI Reading"]=(f"⚪ NEUTRAL ({rsi:.1f})","#8b949e")
        if   macd>macd_sig and macd>0: out["MACD Reading"]=("🟢 BULLISH CROSSOVER — Uptrend confirmed","#3fb950")
        elif macd>macd_sig and macd<0: out["MACD Reading"]=("🔵 RECOVERY — Building momentum","#58a6ff")
        elif macd<macd_sig and macd<0: out["MACD Reading"]=("🔴 BEARISH — Downtrend pressure","#f85149")
        else:                          out["MACD Reading"]=("🟡 BEARISH CROSS — Watch breakdown","#ff7b72")
        if   price>ema20>ema50: out["Trend Structure"]=("🟢 STRONG UPTREND — Price > EMA20 > EMA50","#3fb950")
        elif price>ema20:       out["Trend Structure"]=("🔵 MILD BULLISH — Above short-term avg","#58a6ff")
        elif price<ema20<ema50: out["Trend Structure"]=("🔴 STRONG DOWNTREND — Price < EMA20 < EMA50","#f85149")
        else:                   out["Trend Structure"]=("⚪ SIDEWAYS / MIXED — Consolidation","#8b949e")
        if   rsi>=70 and macd<macd_sig: out["Market Psychology"]=("🔴 DISTRIBUTION — Smart money selling","#f85149")
        elif rsi<=30 and macd>macd_sig: out["Market Psychology"]=("🟢 ACCUMULATION — Smart money buying","#3fb950")
        elif rsi>=60 and macd>macd_sig: out["Market Psychology"]=("🟢 OPTIMISM — Trend followers entering","#3fb950")
        elif rsi<=40 and macd<macd_sig: out["Market Psychology"]=("🟡 PANIC / CAPITULATION — Seller exhaustion","#ff7b72")
        elif rsi>50 and price>ema20:    out["Market Psychology"]=("🔵 HOPEFUL — Buyers in control","#58a6ff")
        else:                           out["Market Psychology"]=("⚪ UNCERTAINTY — Wait for clarity","#8b949e")
        nw=self.current_wave
        wave_psych={
            "3":("🌟 WAVE 3: EUPHORIA — Most powerful, FOMO buying","#f0b429"),
            "5":("🟡 WAVE 5: COMPLACENCY — Late buyers, smart money exiting","#ff7b72"),
            "2":("🔴 WAVE 2: DOUBT/FEAR — Weak hands shaken out","#f85149"),
            "4":("🔴 WAVE 4: FEAR — Shakeout before final leg","#f85149"),
            "C":("🔴 C WAVE: DESPAIR — Deep correction, potential bottom","#f85149"),
            "1":("🟢 WAVE 1: DISBELIEF — Early buyers, most ignore","#3fb950"),
            "A":("🟡 WAVE A: DENIAL — Correction started","#ff7b72"),
            "B":("🟡 WAVE B: HOPE — False bounce, trap!","#ff7b72"),
        }
        out["Wave Psychology"]=wave_psych.get(nw,("⚪ WAVE UNCLEAR — Try different timeframe","#8b949e"))
        return out

    def calculate_signal(self, ind):
        w=self.current_wave; rsi=ind.get("rsi_current",50)
        macd=ind.get("macd_current",0); macd_sig=ind.get("signal_current",0)
        price=self.closes[-1]
        ema10=ind.get("ema10",[price])[-1]; ema20=ind.get("ema20",[price])[-1]
        ema50=ind.get("ema50",[price])[-1]; ema200=ind.get("ema200",[price])[-1]
        score=0; reasons=[]
        wave_scores={"1":2,"3":3,"5":2,"2":-1,"4":-1,"A":-2,"B":0,"C":-2}
        wave_labels={"1":"Wave bullish (impulse)","3":"Wave 3 — strongest move","5":"Wave bullish (final)","2":"Wave corrective (pullback)","4":"Wave corrective (pullback)","A":"Wave A — correction","B":"Wave B — bounce caution","C":"Wave C — deep correction"}
        sc=wave_scores.get(w,0); score+=sc
        if w in wave_labels: reasons.append(wave_labels[w])
        if   rsi>=70: score-=1; reasons.append(f"RSI overbought ({rsi:.0f})")
        elif rsi>=55: score+=1; reasons.append(f"RSI bullish zone ({rsi:.0f})")
        elif rsi<=30: score+=1; reasons.append(f"RSI oversold — reversal ({rsi:.0f})")
        elif rsi<=45: score-=1; reasons.append(f"RSI bearish zone ({rsi:.0f})")
        if macd>macd_sig: score+=1; reasons.append("MACD bullish crossover")
        else:             score-=1; reasons.append("MACD bearish crossover")
        if macd>0: score+=1; reasons.append("MACD above zero")
        else:      score-=1; reasons.append("MACD below zero")
        if   price>ema10>ema20>ema50: score+=2; reasons.append("Perfect EMA alignment (bullish)")
        elif price>ema20>ema50:       score+=1; reasons.append("Price above EMA20 & EMA50")
        elif price<ema10<ema20<ema50: score-=2; reasons.append("Perfect EMA alignment (bearish)")
        elif price<ema20<ema50:       score-=1; reasons.append("Price below EMA20 & EMA50")
        if price>ema200: score+=1; reasons.append("Above EMA200 (bull market)")
        else:            score-=1; reasons.append("Below EMA200 (bear market)")
        if   score>=5:  signal,sig_color,sig_bg="🚀 STRONG BUY","#00ff88","#003322"
        elif score>=2:  signal,sig_color,sig_bg="✅ BUY","#3fb950","#0d2b1a"
        elif score<=-5: signal,sig_color,sig_bg="🔻 STRONG SELL","#ff3344","#330011"
        elif score<=-2: signal,sig_color,sig_bg="❌ SELL","#f85149","#2b0d0d"
        else:           signal,sig_color,sig_bg="⏸ HOLD / WAIT","#f0b429","#2b2200"
        strength=min(100,max(0,int((score+10)/20*100)))
        return {"signal":signal,"score":score,"strength":strength,"color":sig_color,"bg":sig_bg,"reasons":reasons,"wave":w}

    def calculate_trendlines(self):
        if not self.pivots or len(self.pivots)<4: return {}
        n=len(self.closes)
        highs=[(p[0],p[1]) for p in self.pivots if p[2]=="H"]
        lows =[(p[0],p[1]) for p in self.pivots if p[2]=="L"]
        lines={}
        def _fit(points):
            if len(points)<2: return None
            pts=points[-4:]; xs=np.array([p[0] for p in pts],dtype=float); ys=np.array([p[1] for p in pts],dtype=float)
            try:
                coeffs=np.polyfit(xs,ys,1); slope,intercept=coeffs[0],coeffs[1]
                x0=int(xs[0]); x1=int(n*1.05)
                return {"x":[x0,x1],"y":[slope*x0+intercept,slope*x1+intercept],"slope":slope}
            except: return None
        res=_fit(highs)
        if res: res["color"]="#f85149"; res["label"]="Resistance TL"; lines["resistance"]=res
        sup=_fit(lows)
        if sup: sup["color"]="#3fb950"; sup["label"]="Support TL"; lines["support"]=sup
        if res and sup:
            lines["midline"]={"x":res["x"],"y":[(res["y"][0]+sup["y"][0])/2,(res["y"][1]+sup["y"][1])/2],"color":"#8b949e","label":"Midline"}
        return lines

    def calculate_probability(self):
        if not self.pivots or len(self.pivots)<3: return {}
        waves=self.wave_count; w=self.current_wave; score=0; max_score=0; reasons=[]
        if len(waves)>=3:
            for wave in waves:
                sv,ev=wave["start_val"],wave["end_val"]; lbl=wave["label"]; chg=ev-sv
                if lbl=="1":
                    max_score+=10
                    if chg>0: score+=10; reasons.append("✅ Wave 1 direction correct")
                    else: reasons.append("❌ Wave 1 direction wrong")
                elif lbl=="2":
                    max_score+=15; prev=[x for x in waves if x["label"]=="1"]
                    if prev:
                        w1l=abs(prev[0]["end_val"]-prev[0]["start_val"]); ret=abs(chg)/w1l if w1l else 1
                        if 0.236<=ret<=0.786: score+=15; reasons.append("✅ Wave 2 retracement 23–78%")
                        elif 0.1<=ret<=0.99: score+=8; reasons.append("~ Wave 2 retracement OK")
                        else: reasons.append("❌ Wave 2 retracement out of range")
                elif lbl=="3":
                    max_score+=20; prev1=[x for x in waves if x["label"]=="1"]
                    if prev1:
                        w1l=abs(prev1[0]["end_val"]-prev1[0]["start_val"]); w3l=abs(chg)
                        if w3l>=w1l*1.618: score+=20; reasons.append("✅ Wave 3 extended >161.8%")
                        elif w3l>=w1l: score+=14; reasons.append("✅ Wave 3 ≥ Wave 1")
                        else: reasons.append("❌ Wave 3 shortest (violation)")
                elif lbl=="4":
                    max_score+=15; prev3=[x for x in waves if x["label"]=="3"]
                    if prev3:
                        w3l=abs(prev3[0]["end_val"]-prev3[0]["start_val"]); ret=abs(chg)/w3l if w3l else 1
                        if 0.236<=ret<=0.500: score+=15; reasons.append("✅ Wave 4 retracement 23–50%")
                        elif 0.1<=ret<=0.618: score+=8; reasons.append("~ Wave 4 retracement partial")
                        else: reasons.append("❌ Wave 4 deep retracement")
        cl=pd.Series(self.closes)
        rsi_s=100-(100/(1+cl.diff().clip(lower=0).rolling(14).mean()/(-cl.diff().clip(upper=0).rolling(14).mean().replace(0,1e-9))))
        rsi_now=float(rsi_s.iloc[-1]) if not rsi_s.empty else 50
        max_score+=20
        if w in ("1","3","5") and rsi_now>50: score+=20; reasons.append("✅ RSI supports bullish wave")
        elif w in ("2","4","A","C") and rsi_now<50: score+=20; reasons.append("✅ RSI supports corrective wave")
        elif w in ("1","3","5") and rsi_now>40: score+=10; reasons.append("~ RSI neutral-bullish")
        else: reasons.append("❌ RSI diverges from wave")
        base_pct=max(20.0,min(92.0,(score/max_score*100) if max_score>0 else 50))
        if base_pct>=75: confidence=("HIGH","#3fb950")
        elif base_pct>=55: confidence=("MEDIUM","#f0b429")
        else: confidence=("LOW — adjust sensitivity","#f85149")
        return {"probability":round(base_pct,1),"confidence":confidence,
                "continuation":round(base_pct,1),"reversal":round((100-base_pct)*0.7,1),
                "sideways":round((100-base_pct)*0.3,1),"reasons":reasons,"wave":w}

    def generate_hindi_notes(self, tf_label="Daily"):
        w=self.current_wave; waves=self.wave_count; closes=self.closes; pvts=self.pivots
        wave_durations=[abs(wave["end_idx"]-wave["start_idx"]) for wave in waves if abs(wave["end_idx"]-wave["start_idx"])>0]
        avg_candles=int(np.mean(wave_durations)) if wave_durations else 10
        tf_map={"1 Hour":("घंटे",1),"4 Hours":("घंटे",4),"Daily":("दिन",1),"Weekly":("सप्ताह",1),"Monthly":("महीने",1)}
        unit_label,multiplier=tf_map.get(tf_label,("दिन",1))
        wave_desc={
            "1":{"title":"🟢 पहली लहर (Wave 1) में हैं","detail":"बाज़ार नई तेज़ी की शुरुआत में है। ज़्यादातर निवेशक इस पर विश्वास नहीं करते।","action":"📌 सुझाव: गिरावट पर धीरे-धीरे ख़रीदारी करें। SL पिछले Low के नीचे।","next_wave":"दूसरी लहर (Wave 2) — सुधार","next_desc":"38% से 61.8% तक नीचे आ सकता है। घबराएँ नहीं।","color":"#3fb950"},
            "2":{"title":"🟡 दूसरी लहर (Wave 2) — सुधार चल रहा है","detail":"Wave 1 के बाद सुधार है। Wave 1 का Low नहीं टूटना चाहिए।","action":"📌 सुझाव: 61.8% Fibonacci support पर ख़रीदारी का अवसर देखें।","next_wave":"तीसरी लहर (Wave 3) — सबसे शक्तिशाली!","next_desc":"Wave 3 सबसे लंबी और तेज़ लहर। 161.8% या ज़्यादा हो सकती है।","color":"#ff7b72"},
            "3":{"title":"🌟 तीसरी लहर (Wave 3) — सबसे शक्तिशाली!","detail":"सबसे तेज़ लहर। Volume सबसे ज़्यादा। अधिकांश यहाँ Enter करते हैं।","action":"📌 सुझाव: Trend के साथ चलें। Trailing Stop Loss रखें।","next_wave":"चौथी लहर (Wave 4) — मध्यम सुधार","next_desc":"23% से 38% सुधार आएगा। Wave 1 High से ऊपर रहेगा।","color":"#f0b429"},
            "4":{"title":"🟡 चौथी लहर (Wave 4) — विश्राम/सुधार","detail":"Wave 3 के बाद आराम। Sideways या धीरे नीचे जा सकता है।","action":"📌 सुझाव: 38.2% Fib support पर ख़रीदारी की तैयारी करें।","next_wave":"पाँचवीं लहर (Wave 5) — अंतिम तेज़ी","next_desc":"नई ऊँचाई छू सकता है। Wave 3 से कमज़ोर। Divergence पर सतर्क।","color":"#ff7b72"},
            "5":{"title":"🟡 पाँचवीं लहर (Wave 5) — अंतिम चरण!","detail":"आख़िरी लहर। RSI Divergence। Smart money बाहर निकल रहा है।","action":"📌 सुझाव: मुनाफ़ा बुक करें। नई ख़रीदारी से बचें।","next_wave":"A-B-C सुधार — बड़ी गिरावट","next_desc":"38% से 61.8% तक गहरा सुधार आ सकता है।","color":"#ff7b72"},
            "A":{"title":"🔴 A लहर — सुधार शुरू हो गया","detail":"बड़ा सुधार शुरू। A लहर तेज़ और गहरी होती है।","action":"📌 सुझाव: Long position कम करें। Hedging करें।","next_wave":"B लहर — उछाल/Bounce","next_desc":"50-61.8% तक वापस उछलेगा। जाल हो सकता है!","color":"#f85149"},
            "B":{"title":"🟡 B लहर — उछाल/जाल — सावधान!","detail":"A के बाद का उछाल। बहुत से लोग यहाँ ग़लती से ख़रीदते हैं।","action":"📌 सुझाव: उछाल पर बेचें (Sell on Rise)। C लहर की तैयारी।","next_wave":"C लहर — गहरी गिरावट","next_desc":"C लहर सबसे दर्दनाक। A जितनी या उससे बड़ी।","color":"#ff7b72"},
            "C":{"title":"🔴 C लहर — गहरी गिरावट","detail":"सुधार की सबसे दर्दनाक लहर। Panic selling यहाँ दिखती है।","action":"📌 सुझाव: घबराकर मत बेचें। 61.8-78.6% Fib पर नज़र रखें।","next_wave":"नई Wave 1 — नई तेज़ी","next_desc":"C ख़त्म होने पर नया Bullish cycle शुरू होगा।","color":"#f85149"},
            "?":{"title":"⚪ Wave अस्पष्ट है","detail":"Pattern साफ़ नहीं। Sensitivity बदलें या दूसरा Timeframe।","action":"📌 सुझाव: Daily और Weekly दोनों देखें। Sensitivity 2-5% आज़माएँ।","next_wave":"अज्ञात","next_desc":"Pattern स्पष्ट नहीं — अधिक डेटा ज़रूरी।","color":"#8b949e"},
        }
        info=wave_desc.get(w,wave_desc["?"])
        if pvts and len(pvts)>=2:
            last_wave_start=pvts[-2][0]; candles_elapsed=len(closes)-1-last_wave_start
            candles_left=max(1,avg_candles-candles_elapsed)
            remaining_str=f"लगभग {candles_left*multiplier} और {unit_label} शेष"
            progress_pct=min(99,int(candles_elapsed/max(avg_candles,1)*100))
        else:
            remaining_str="अनुमान उपलब्ध नहीं"; progress_pct=50
        return {"wave":w,"title":info["title"],"detail":info["detail"],"action":info["action"],
                "next_wave":info["next_wave"],"next_desc":info["next_desc"],"color":info["color"],
                "avg_duration":f"लगभग {avg_candles*multiplier} {unit_label}",
                "remaining":remaining_str,"progress_pct":progress_pct}


# ═══════════════════════════════════════════════════════
#               DATA FETCHING
# ═══════════════════════════════════════════════════════
@st.cache_data(ttl=300, show_spinner=False)
def fetch_data(symbol, interval, period):
    try:
        df = yf.download(symbol, interval=interval, period=period,
                         auto_adjust=True, progress=False)
        if df.empty:
            return None
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        df = df.dropna(subset=["Close"])
        return df
    except Exception:
        return None

@st.cache_data(ttl=120, show_spinner=False)
def fetch_watchlist_price(symbol):
    try:
        tk = yf.Ticker(symbol)
        df1m = tk.history(period="1d", interval="1m")
        if not df1m.empty:
            price  = float(df1m["Close"].iloc[-1])
            d_high = float(df1m["High"].max())
            d_low  = float(df1m["Low"].min())
            info   = tk.fast_info
            prev   = getattr(info,"previous_close",None)
            if prev is None:
                df5d = tk.history(period="5d", interval="1d")
                prev = float(df5d["Close"].iloc[-2]) if len(df5d)>=2 else price
            return price, float(prev), d_high, d_low
        df5d = tk.history(period="5d", interval="1d")
        if not df5d.empty:
            price = float(df5d["Close"].iloc[-1])
            prev  = float(df5d["Close"].iloc[-2]) if len(df5d)>=2 else price
            return price, prev, float(df5d["High"].iloc[-1]), float(df5d["Low"].iloc[-1])
        return None
    except Exception:
        # Auto-try .NS suffix for Indian stocks
        if "." not in symbol:
            for suffix in [".NS", ".BO"]:
                try:
                    tk2 = yf.Ticker(symbol+suffix)
                    df1m = tk2.history(period="1d", interval="1m")
                    if not df1m.empty:
                        price  = float(df1m["Close"].iloc[-1])
                        d_high = float(df1m["High"].max())
                        d_low  = float(df1m["Low"].min())
                        info   = tk2.fast_info
                        prev   = getattr(info,"previous_close",None) or price
                        return price, float(prev), d_high, d_low
                except: pass
        return None


# ═══════════════════════════════════════════════════════
#               PLOTLY CHART BUILDER
# ═══════════════════════════════════════════════════════
def build_chart(df, engine, ind, waves, fib_levels, trendlines):
    dates = df.index
    n     = len(dates)

    # Subplots: candle | RSI | MACD | Volume
    fig = make_subplots(
        rows=4, cols=1, shared_xaxes=True,
        row_heights=[0.55, 0.15, 0.15, 0.15],
        vertical_spacing=0.02
    )

    # ── 1. Candlestick ──
    fig.add_trace(go.Candlestick(
        x=dates, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        increasing_line_color="#3fb950", decreasing_line_color="#f85149",
        name="Price"
    ), row=1, col=1)

    # ── 2. Bollinger Bands ──
    fig.add_trace(go.Scatter(x=dates, y=ind["bb_up"],  line=dict(color="#bc8cff",width=1,dash="dot"), name="BB Upper", opacity=0.6), row=1, col=1)
    fig.add_trace(go.Scatter(x=dates, y=ind["bb_low"], line=dict(color="#bc8cff",width=1,dash="dot"), name="BB Lower", opacity=0.6, fill="tonexty", fillcolor="rgba(188,140,255,0.04)"  ), row=1, col=1)
    fig.add_trace(go.Scatter(x=dates, y=ind["bb_mid"], line=dict(color="#bc8cff",width=1,dash="dash"), name="BB Mid", opacity=0.5), row=1, col=1)

    # ── 3. EMA lines ──
    ema_cfg = [("ema10","#58a6ff",1,"EMA 10"),("ema20","#f0b429",1,"EMA 20"),
               ("ema50","#3fb950",1.5,"EMA 50"),("ema100","#ff7b72",1.5,"EMA 100"),
               ("ema200","#bc8cff",2,"EMA 200")]
    for key,color,width,label in ema_cfg:
        fig.add_trace(go.Scatter(x=dates, y=ind[key], line=dict(color=color,width=width), name=label, opacity=0.8), row=1, col=1)

    # ── 4. DMA lines ──
    dma_cfg = [("dma50","#3fb950",1,"DMA 50"),("dma100","#ff7b72",1,"DMA 100"),("dma200","#bc8cff",1.5,"DMA 200")]
    for key,color,width,label in dma_cfg:
        fig.add_trace(go.Scatter(x=dates, y=ind[key], line=dict(color=color,width=width,dash="dash"), name=label, opacity=0.5), row=1, col=1)

    # ── 5. Trendlines ──
    for tl_key, tl in trendlines.items():
        x_vals = [dates[min(tl["x"][0],n-1)], dates[min(tl["x"][1],n-1)]]
        fig.add_trace(go.Scatter(x=x_vals, y=tl["y"], mode="lines",
            line=dict(color=tl["color"],width=2,dash="dash"), name=tl["label"], opacity=0.8), row=1, col=1)

    # ── 6. Elliott Wave lines + labels ──
    wave_colors={"1":"#00d48a","2":"#f85149","3":"#f0b429","4":"#f85149","5":"#00d48a","A":"#ff7b72","B":"#58a6ff","C":"#ff7b72"}
    for wave in waves:
        si,ei = wave["start_idx"], wave["end_idx"]
        if si>=n or ei>=n: continue
        xs = [dates[si], dates[ei]]
        ys = [wave["start_val"], wave["end_val"]]
        col = wave_colors.get(wave["label"],"#8b949e")
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines+markers",
            line=dict(color=col,width=2.5), marker=dict(size=8,color=col),
            name=f"Wave {wave['label']}", showlegend=False), row=1, col=1)
        mid_x = dates[min((si+ei)//2, n-1)]
        mid_y = (wave["start_val"]+wave["end_val"])/2
        diff  = abs(wave["end_val"]-wave["start_val"])
        fig.add_annotation(x=mid_x, y=mid_y+(diff*0.08), text=f"<b>{wave['label']}</b>",
            font=dict(size=14,color=col), showarrow=False, row=1, col=1)

    # ── 7. Fibonacci horizontal lines ──
    fib_colors={"23.6%":"#8b949e","38.2%":"#58a6ff","50.0%":"#f0b429","61.8%":"#3fb950","78.6%":"#bc8cff"}
    for level, price in fib_levels.get("Support",{}).items():
        col=fib_colors.get(level,"#8b949e")
        fig.add_hline(y=price, line=dict(color=col,width=1,dash="dot"),
                      annotation_text=f"S {level} {price:,.1f}", annotation_font_size=9,
                      annotation_font_color=col, row=1, col=1)

    # ── 8. RSI ──
    fig.add_trace(go.Scatter(x=dates, y=ind["rsi"], line=dict(color="#f0b429",width=1.5), name="RSI"), row=2, col=1)
    fig.add_hline(y=70, line=dict(color="#f85149",width=1,dash="dot"), row=2, col=1)
    fig.add_hline(y=30, line=dict(color="#3fb950",width=1,dash="dot"), row=2, col=1)
    fig.add_hline(y=50, line=dict(color="#8b949e",width=1,dash="dot"), row=2, col=1)

    # ── 9. MACD ──
    hist_colors=["#3fb950" if v>=0 else "#f85149" for v in ind["macd_hist"]]
    fig.add_trace(go.Bar(x=dates, y=ind["macd_hist"], marker_color=hist_colors, name="MACD Hist", opacity=0.7), row=3, col=1)
    fig.add_trace(go.Scatter(x=dates, y=ind["macd"],        line=dict(color="#58a6ff",width=1.5), name="MACD"), row=3, col=1)
    fig.add_trace(go.Scatter(x=dates, y=ind["macd_signal"], line=dict(color="#f85149",width=1.5), name="Signal"), row=3, col=1)

    # ── 10. Volume ──
    if "volume" in ind:
        vol_colors=["#3fb950" if df["Close"].iloc[i]>=df["Open"].iloc[i] else "#f85149" for i in range(n)]
        fig.add_trace(go.Bar(x=dates, y=ind["volume"], marker_color=vol_colors, name="Volume", opacity=0.6), row=4, col=1)
        fig.add_trace(go.Scatter(x=dates, y=ind["volume_ma"], line=dict(color="#f0b429",width=1.5), name="Vol MA20"), row=4, col=1)

    # ── Layout ──
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0d1117",
        plot_bgcolor="#0d1117",
        font=dict(family="Segoe UI",color="#e6edf3"),
        xaxis_rangeslider_visible=False,
        legend=dict(orientation="h", y=-0.05, font=dict(size=9)),
        margin=dict(l=5, r=5, t=10, b=5),
        height=750,
        hovermode="x unified",
    )
    fig.update_yaxes(gridcolor="#21262d", zerolinecolor="#21262d")
    fig.update_xaxes(gridcolor="#21262d", showspikes=True, spikecolor="#58a6ff")
    fig.update_yaxes(title_text="RSI", row=2, col=1)
    fig.update_yaxes(title_text="MACD", row=3, col=1)
    fig.update_yaxes(title_text="Vol", row=4, col=1)

    return fig


# ═══════════════════════════════════════════════════════
#               MAIN APP
# ═══════════════════════════════════════════════════════
def main():
    # ── Session state init ──
    if "watchlist" not in st.session_state:
        st.session_state.watchlist = list(WATCHLIST_DEFAULT)
    if "analyzed" not in st.session_state:
        st.session_state.analyzed = False
    if "result" not in st.session_state:
        st.session_state.result = None

    # ═══ SIDEBAR ═══════════════════════════════════════
    with st.sidebar:
        st.markdown("## 📈 Elliott Wave Pro")
        st.divider()

        cat = st.selectbox("📂 Category", list(ASSETS.keys()), key="cat")
        asset_names = list(ASSETS[cat].keys())
        asset_name  = st.selectbox("💹 Asset", asset_names, key="asset")
        symbol      = ASSETS[cat][asset_name]

        # Manual symbol override
        custom_sym = st.text_input("🔍 Or type symbol (e.g. IDEA.NS)", value="", key="custom")
        if custom_sym.strip():
            symbol     = custom_sym.strip().upper()
            asset_name = symbol

        tf    = st.selectbox("⏱ Timeframe", list(TIMEFRAMES.keys()), index=2, key="tf")
        sens  = st.slider("🎯 Wave Sensitivity %", 1.0, 8.0, 3.0, 0.5, key="sens")

        st.divider()
        analyze_btn   = st.button("🔍 ANALYZE", use_container_width=True)
        auto_refresh  = st.toggle("🔄 Auto-refresh (5 min)", value=False)

        if auto_refresh:
            import time
            st.caption(f"⏰ Next refresh in 5 min")

        st.divider()
        st.caption(f"Symbol: `{symbol}`")
        st.caption(f"Timeframe: {tf}")

    # ═══ TOP BAR ═══════════════════════════════════════
    st.markdown(f"""
    <div style='background:#161b22;border:1px solid #30363d;border-radius:10px;padding:10px 16px;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;'>
      <div>
        <span style='font-size:20px;font-weight:800;color:#f0b429;'>📈 Elliott Wave Analyzer Pro</span>
        <span style='font-size:12px;color:#8b949e;margin-left:12px;'>Live Market Intelligence</span>
      </div>
      <div style='font-size:11px;color:#8b949e;'>{datetime.now().strftime('%d %b %Y  %H:%M:%S')}</div>
    </div>
    """, unsafe_allow_html=True)

    # ═══ ANALYZE ════════════════════════════════════════
    if analyze_btn or (auto_refresh and st.session_state.analyzed):
        interval, period = TIMEFRAMES[tf]
        with st.spinner(f"📡 Fetching live data for {asset_name}..."):
            df = fetch_data(symbol, interval, period)

        if df is None or len(df) < 50:
            st.error(f"❌ No data for **{symbol}**. Check symbol or try another timeframe.")
            if "." not in symbol:
                st.info("💡 For Indian NSE stocks add **.NS**  e.g. `IDEA.NS`  |  For BSE add **.BO**")
            return

        engine = ElliottWaveEngine(df, sensitivity=sens)
        engine.find_pivots()
        waves = engine.identify_waves()
        ind   = engine.calculate_indicators()
        fib   = engine.calculate_fibonacci_levels()
        trendlines = engine.calculate_trendlines()
        signal = engine.calculate_signal(ind)
        pred   = engine.predict_next_move()
        psych  = engine.psychology_reading(ind)
        prob   = engine.calculate_probability()
        hindi  = engine.generate_hindi_notes(tf)

        st.session_state.result = dict(df=df, engine=engine, waves=waves, ind=ind, fib=fib,
                                       trendlines=trendlines, signal=signal, pred=pred, psych=psych,
                                       prob=prob, hindi=hindi, symbol=symbol,
                                       asset_name=asset_name, tf=tf)
        st.session_state.analyzed = True
        fetch_data.clear()   # clear cache so next analyze gets fresh data

    # ═══ RESULTS ════════════════════════════════════════
    if st.session_state.analyzed and st.session_state.result:
        r = st.session_state.result
        df     = r["df"]
        signal = r["signal"]
        ind    = r["ind"]
        waves  = r["waves"]
        fib    = r["fib"]
        prob   = r["prob"]
        pred   = r["pred"]
        psych  = r["psych"]
        hindi  = r["hindi"]
        engine = r["engine"]

        # ── Price header bar ──
        price_now = float(df["Close"].iloc[-1])
        price_prev = float(df["Close"].iloc[-2]) if len(df)>1 else price_now
        chg = price_now - price_prev
        pct = (chg/price_prev*100) if price_prev else 0
        chg_color  = "#3fb950" if chg>=0 else "#f85149"
        chg_arrow  = "▲" if chg>=0 else "▼"

        c1,c2,c3,c4 = st.columns([2,2,2,2])
        c1.markdown(f"""
        <div class='metric-tile'>
          <div class='metric-label'>{r['asset_name']}</div>
          <div class='metric-value' style='color:{chg_color};font-size:20px;'>{price_now:,.2f}</div>
        </div>""", unsafe_allow_html=True)
        c2.markdown(f"""
        <div class='metric-tile'>
          <div class='metric-label'>Change</div>
          <div class='metric-value' style='color:{chg_color};'>{chg_arrow} {abs(chg):,.2f} ({abs(pct):.2f}%)</div>
        </div>""", unsafe_allow_html=True)
        c3.markdown(f"""
        <div class='metric-tile'>
          <div class='metric-label'>Current Wave</div>
          <div class='wave-badge'>{engine.current_wave}</div>
        </div>""", unsafe_allow_html=True)
        c4.markdown(f"""
        <div class='metric-tile'>
          <div class='metric-label'>Signal</div>
          <div class='signal-badge' style='background:{signal["bg"]};color:{signal["color"]};font-size:13px;padding:4px 10px;'>{signal["signal"]}</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        # ═══ TABS ════════════════════════════════════════
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📈 Chart", "🔍 Analysis", "📊 Watchlist", "🇮🇳 Hindi", "📚 Guide", "➕ Add"
        ])

        # ─────────────────────── TAB 1: CHART ──────────
        with tab1:
            fig = build_chart(df, engine, ind, waves, fib, r["trendlines"])
            st.plotly_chart(fig, use_container_width=True, config={
                "displayModeBar": True,
                "modeBarButtonsToRemove": ["lasso2d","select2d"],
                "scrollZoom": True,
                "responsive": True,
            })
            rsi_val = ind["rsi_current"]
            macd_val = ind["macd_current"]
            st.markdown(f"""
            <div style='display:flex;gap:8px;flex-wrap:wrap;margin-top:-10px;'>
              <span style='background:#161b22;border:1px solid #30363d;border-radius:6px;padding:4px 10px;font-size:12px;color:#f0b429;'>RSI: {rsi_val:.1f}</span>
              <span style='background:#161b22;border:1px solid #30363d;border-radius:6px;padding:4px 10px;font-size:12px;color:#58a6ff;'>MACD: {macd_val:.3f}</span>
              <span style='background:#161b22;border:1px solid #30363d;border-radius:6px;padding:4px 10px;font-size:12px;color:#8b949e;'>EMA200: {ind["ema200"][-1]:,.1f}</span>
              <span style='background:#161b22;border:1px solid #30363d;border-radius:6px;padding:4px 10px;font-size:12px;color:#3fb950;'>Waves: {len(waves)}</span>
              <span style='background:#161b22;border:1px solid #30363d;border-radius:6px;padding:4px 10px;font-size:12px;color:#f0b429;'>Prob: {prob.get("probability","–")}%</span>
            </div>""", unsafe_allow_html=True)

        # ─────────────────────── TAB 2: ANALYSIS ───────
        with tab2:
            # Signal card
            st.markdown(f"""
            <div class='card' style='border-color:{signal["color"]};background:{signal["bg"]};text-align:center;'>
              <div style='font-size:28px;font-weight:900;color:{signal["color"]};'>{signal["signal"]}</div>
              <div style='color:#8b949e;font-size:12px;margin-top:4px;'>Score: {signal["score"]}  |  Strength: {signal["strength"]}%</div>
            </div>""", unsafe_allow_html=True)
            st.progress(signal["strength"]/100)

            # Signal reasons
            with st.expander("📋 Signal Reasons", expanded=False):
                for r_txt in signal["reasons"]:
                    st.markdown(f"• {r_txt}")

            col1, col2 = st.columns(2)

            with col1:
                # Wave count
                st.markdown("<div class='card'><div class='card-title'>📊 Wave Count</div>", unsafe_allow_html=True)
                if waves:
                    wave_colors={"1":"#00d48a","2":"#f85149","3":"#f0b429","4":"#f85149","5":"#00d48a","A":"#ff7b72","B":"#58a6ff","C":"#ff7b72"}
                    for wv in waves:
                        col=wave_colors.get(wv["label"],"#8b949e")
                        chg=wv["end_val"]-wv["start_val"]; pct_chg=chg/wv["start_val"]*100 if wv["start_val"] else 0
                        st.markdown(f'<span style="background:{col}22;border:1px solid {col};color:{col};border-radius:4px;padding:2px 8px;font-weight:700;">W{wv["label"]}</span> {wv["start_val"]:,.1f} → {wv["end_val"]:,.1f} <span style="color:{col}">({pct_chg:+.1f}%)</span><br>', unsafe_allow_html=True)
                    st.markdown(f'<div style="margin-top:6px;"><b>Next Wave:</b> <span style="color:#f0b429;font-size:18px;font-weight:800;">{engine.current_wave}</span></div>', unsafe_allow_html=True)
                else:
                    st.info("No clear wave pattern detected. Try adjusting sensitivity.")
                st.markdown("</div>", unsafe_allow_html=True)

                # Probability
                if prob:
                    conf_lbl, conf_col = prob["confidence"]
                    st.markdown(f"""
                    <div class='card'>
                      <div class='card-title'>🎯 Wave Probability</div>
                      <div style='font-size:28px;font-weight:800;color:{conf_col};'>{prob["probability"]}%</div>
                      <div style='color:{conf_col};font-size:12px;'>{conf_lbl}</div>
                      <div style='margin-top:8px;font-size:12px;color:#8b949e;'>
                        Continuation: <b style='color:#3fb950;'>{prob["continuation"]}%</b>&nbsp;&nbsp;
                        Reversal: <b style='color:#f85149;'>{prob["reversal"]}%</b>&nbsp;&nbsp;
                        Sideways: <b style='color:#8b949e;'>{prob["sideways"]}%</b>
                      </div>
                    </div>""", unsafe_allow_html=True)

            with col2:
                # Predictions
                if pred:
                    st.markdown("<div class='card'><div class='card-title'>🎯 Price Predictions</div>", unsafe_allow_html=True)
                    for k,(v,c) in pred.items():
                        st.markdown(f'<div style="margin-bottom:4px;"><span style="color:#8b949e;font-size:11px;">{k}</span><br><span style="color:{c};font-weight:700;">{v}</span></div>', unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                # Psychology
                if psych:
                    st.markdown("<div class='card'><div class='card-title'>🧠 Market Psychology</div>", unsafe_allow_html=True)
                    for k,(v,c) in psych.items():
                        st.markdown(f'<div style="margin-bottom:5px;"><span style="color:#8b949e;font-size:10px;">{k}</span><br><span style="color:{c};font-size:12px;">{v}</span></div>', unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

            # Fibonacci
            st.markdown("<div class='card'><div class='card-title'>📐 Fibonacci Levels</div>", unsafe_allow_html=True)
            fc1, fc2 = st.columns(2)
            with fc1:
                st.markdown("**🔵 Support (Retracement)**")
                for lbl,price_val in fib.get("Support",{}).items():
                    st.markdown(f'`{lbl}` → <span style="color:#58a6ff;font-weight:700;">{price_val:,.2f}</span>', unsafe_allow_html=True)
            with fc2:
                st.markdown("**🟡 Targets (Extension)**")
                for lbl,price_val in fib.get("Targets",{}).items():
                    st.markdown(f'`{lbl}` → <span style="color:#f0b429;font-weight:700;">{price_val:,.2f}</span>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # ─────────────────────── TAB 3: WATCHLIST ──────
        with tab3:
            st.markdown("### 👁 Live Market Watchlist")
            st.caption("Prices update every 2 minutes from cache. Click Refresh to force-update.")

            if st.button("🔄 Refresh Prices", key="wl_refresh"):
                fetch_watchlist_price.clear()

            wl_data = []
            with st.spinner("Fetching watchlist..."):
                for name, sym in st.session_state.watchlist:
                    result = fetch_watchlist_price(sym)
                    if result:
                        price_w, prev_w, high_w, low_w = result
                        chg_w  = price_w - prev_w
                        pct_w  = (chg_w/prev_w*100) if prev_w else 0
                        sig_w  = "BUY" if pct_w>=2 else ("SELL" if pct_w<=-2 else "HOLD")
                        wl_data.append({"Asset":name,"Price":f"{price_w:,.2f}","Chg":f"{chg_w:+,.2f}","% Chg":f"{'+' if pct_w>=0 else ''}{pct_w:.2f}%","High":f"{high_w:,.2f}","Low":f"{low_w:,.2f}","Signal":sig_w})
                    else:
                        wl_data.append({"Asset":name,"Price":"–","Chg":"–","% Chg":"–","High":"–","Low":"–","Signal":"ERR"})

            if wl_data:
                wl_df = pd.DataFrame(wl_data)
                st.dataframe(wl_df, use_container_width=True, hide_index=True,
                    column_config={
                        "Asset":  st.column_config.TextColumn(width="medium"),
                        "Price":  st.column_config.TextColumn(width="small"),
                        "Chg":    st.column_config.TextColumn(width="small"),
                        "% Chg":  st.column_config.TextColumn(width="small"),
                        "Signal": st.column_config.TextColumn(width="small"),
                    })

        # ─────────────────────── TAB 4: HINDI ──────────
        with tab4:
            st.markdown("### 🇮🇳 Hindi Wave Notes — हिंदी में विश्लेषण")
            h = hindi
            st.markdown(f"""
            <div class='hindi-card' style='border-left-color:{h["color"]};'>
              <div style='font-size:18px;font-weight:800;color:{h["color"]};margin-bottom:8px;'>{h["title"]}</div>
              <div style='color:#e6edf3;margin-bottom:10px;'>{h["detail"]}</div>
              <div style='background:#0d1117;border-radius:6px;padding:10px;color:#f0b429;'>{h["action"]}</div>
            </div>""", unsafe_allow_html=True)

            st.markdown(f"""
            <div class='hindi-card' style='border-left-color:#58a6ff;'>
              <div style='font-size:14px;font-weight:700;color:#58a6ff;margin-bottom:6px;'>⏭ अगली लहर: {h["next_wave"]}</div>
              <div style='color:#e6edf3;'>{h["next_desc"]}</div>
            </div>""", unsafe_allow_html=True)

            col_h1, col_h2 = st.columns(2)
            with col_h1:
                st.markdown(f"""
                <div class='hindi-card'>
                  <div style='color:#8b949e;font-size:11px;'>⏱ औसत अवधि</div>
                  <div style='color:#f0b429;font-weight:700;font-size:15px;'>{h["avg_duration"]}</div>
                </div>""", unsafe_allow_html=True)
            with col_h2:
                st.markdown(f"""
                <div class='hindi-card'>
                  <div style='color:#8b949e;font-size:11px;'>⏳ शेष समय</div>
                  <div style='color:#58a6ff;font-weight:700;font-size:15px;'>{h["remaining"]}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("**📊 Wave Progress**")
            st.progress(h["progress_pct"]/100, text=f"{h['progress_pct']}% complete")

        # ─────────────────────── TAB 5: GUIDE ──────────
        with tab5:
            st.markdown("### 📚 Elliott Wave Theory Guide")
            st.markdown("---")
            with st.expander("📈 Impulse Wave (1-2-3-4-5)", expanded=True):
                st.markdown("""
**Impulse waves move IN the direction of the main trend.**

| Wave | Direction | Key Rule |
|------|-----------|----------|
| **1** | With trend | First move, usually small |
| **2** | Against | Never exceeds wave 1 start |
| **3** | With trend | Longest, most powerful |
| **4** | Against | Never enters wave 1 territory |
| **5** | With trend | Final push, often with RSI divergence |

🎯 **Golden Rule:** Wave 3 is NEVER the shortest impulse wave.
                """)
            with st.expander("📉 Corrective Wave (A-B-C)"):
                st.markdown("""
**Corrective waves move AGAINST the main trend.**

| Wave | Character |
|------|-----------|
| **A** | Sharp drop — most ignore it |
| **B** | Fake bounce — many buy this trap |
| **C** | Brutal decline — panic selling |

⚠️ **Warning:** B wave looks like a new uptrend but is NOT — it is a trap!
                """)
            with st.expander("📐 Fibonacci Ratios"):
                st.markdown("""
| Ratio | Use |
|-------|-----|
| **23.6%** | Shallow retracement — strong trend |
| **38.2%** | Wave 4 retracement target |
| **50.0%** | Psychological level |
| **61.8%** | Golden ratio — Wave 2 target |
| **78.6%** | Deep retracement — possible reversal |
| **161.8%** | Wave 3 extension target |
| **261.8%** | Extended wave target |
                """)
            with st.expander("🧠 Market Psychology Cycle"):
                st.markdown("""
```
Wave 1:  Disbelief 🤔
Wave 2:  Fear / Doubt 😨
Wave 3:  Optimism → Euphoria 🚀
Wave 4:  Anxiety / Concern 😰
Wave 5:  Complacency (smart $ exits) 😐
Wave A:  Denial 🙈
Wave B:  Hope (false) 🙏
Wave C:  Capitulation / Despair 💥
         ↕ ← This is the BEST buying zone!
```
                """)
            with st.expander("💡 Beginner Tips"):
                st.markdown("""
1. **Always trade with the trend** — waves 1, 3, 5 go with trend; 2, 4, A, C go against
2. **Wave 3 is your best trade** — enter on Wave 2 completion
3. **Never average down in Wave C** — it may go deeper
4. **Use multiple timeframes** — daily + weekly gives best picture
5. **Fibonacci + Elliott = Power combo** — always check Fib levels at wave end points
6. **Volume confirms waves** — should be highest in wave 3
7. **RSI divergence warns wave 5 end** — watch for bearish divergence
                """)

        # ─────────────────────── TAB 6: ADD SYMBOL ─────
        with tab6:
            st.markdown("### ➕ Manage Watchlist")
            st.markdown("Add any stock, index, commodity or crypto to your watchlist.")

            with st.form("add_form", clear_on_submit=True):
                fc1, fc2 = st.columns(2)
                with fc1:
                    new_name = st.text_input("Display Name", placeholder="e.g. Idea Cellular")
                with fc2:
                    new_sym  = st.text_input("Symbol", placeholder="e.g. IDEA.NS")
                submitted = st.form_submit_button("➕ Add to Watchlist", use_container_width=True)
                if submitted:
                    if not new_name or not new_sym:
                        st.error("Please enter both a name and symbol.")
                    elif any(s==new_sym.upper() for _,s in st.session_state.watchlist):
                        st.warning(f"⚠ {new_sym.upper()} is already in your watchlist.")
                    else:
                        sym_to_add = new_sym.strip().upper()
                        # Auto-try .NS if plain Indian symbol
                        test_result = fetch_watchlist_price(sym_to_add)
                        if test_result is None and "." not in sym_to_add:
                            if fetch_watchlist_price(sym_to_add+".NS"):
                                sym_to_add += ".NS"
                        st.session_state.watchlist.append((new_name.strip(), sym_to_add))
                        st.success(f"✅ Added **{new_name}** ({sym_to_add}) to watchlist!")
                        fetch_watchlist_price.clear()

            st.markdown("---")
            st.markdown("**Current Watchlist**")
            remove_list = []
            for i,(name,sym) in enumerate(st.session_state.watchlist):
                col_n, col_s, col_rm = st.columns([3,2,1])
                col_n.text(name)
                col_s.code(sym)
                if col_rm.button("✕", key=f"rm_{i}"):
                    remove_list.append(i)

            for idx in sorted(remove_list, reverse=True):
                removed = st.session_state.watchlist.pop(idx)
                st.info(f"Removed {removed[0]}")
                st.rerun()

    else:
        # ── Welcome screen ──
        st.markdown("""
        <div style='text-align:center;padding:40px 20px;'>
          <div style='font-size:60px;'>📈</div>
          <div style='font-size:24px;font-weight:800;color:#f0b429;margin:10px 0;'>Elliott Wave Analyzer Pro</div>
          <div style='color:#8b949e;font-size:14px;max-width:400px;margin:0 auto;'>
            Select an asset from the <b style='color:#58a6ff;'>sidebar ←</b>, choose your timeframe,
            and tap <b style='color:#f0b429;'>ANALYZE</b> to get live Elliott Wave analysis.
          </div>
        </div>
        """, unsafe_allow_html=True)

        c1,c2,c3,c4 = st.columns(4)
        for col, emoji, title, desc in [
            (c1,"🌊","Elliott Waves","Auto-detect 5-wave impulse & ABC corrective"),
            (c2,"📐","Fibonacci","Support, resistance & price targets"),
            (c3,"🎯","Signals","BUY / SELL / HOLD with strength score"),
            (c4,"🇮🇳","Hindi Notes","Full analysis in Hindi language"),
        ]:
            col.markdown(f"""
            <div class='card' style='text-align:center;'>
              <div style='font-size:28px;'>{emoji}</div>
              <div style='font-weight:700;color:#f0b429;margin:4px 0;'>{title}</div>
              <div style='font-size:11px;color:#8b949e;'>{desc}</div>
            </div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
