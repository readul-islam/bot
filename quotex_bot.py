# """
# Quotex Trading Bot - 3 Candle Analysis
# Analyzes the last 3 candles before market signals
# """

# import os
# import time
# import json
# import asyncio
# import ssl
# import certifi
# from datetime import datetime
# from typing import List, Dict, Optional
# from collections import deque
# from dotenv import load_dotenv
# from colorama import init, Fore, Style
# from tabulate import tabulate

# # Fix SSL certificate issues on macOS
# # Set environment variables to use certifi's certificate bundle
# cert_path = certifi.where()
# os.environ['REQUESTS_CA_BUNDLE'] = cert_path
# os.environ['SSL_CERT_FILE'] = cert_path
# os.environ['CURL_CA_BUNDLE'] = cert_path

# # Monkey-patch ssl.create_default_context to always use certifi certificates
# # This ensures pyquotex uses certifi certificates when creating SSL contexts
# _original_create_default_context = ssl.create_default_context

# def _patched_create_default_context(*args, **kwargs):
#     """Patched version that always includes certifi certificates"""
#     # Always use certifi certificates if cafile is not explicitly provided
#     if 'cafile' not in kwargs and 'cadata' not in kwargs:
#         # Create context with certifi certificates
#         context = _original_create_default_context(*args, **kwargs)
#         # Load certifi certificates into the context
#         try:
#             context.load_verify_locations(cert_path)
#         except Exception:
#             # If that fails, create a new context with cafile parameter
#             kwargs['cafile'] = cert_path
#             context = _original_create_default_context(*args, **kwargs)
#         return context
#     # If cafile is already specified, use original
#     return _original_create_default_context(*args, **kwargs)

# # Patch ssl module
# ssl.create_default_context = _patched_create_default_context

# try:
#     from pyquotex.stable_api import Quotex
# except ImportError:
#     try:
#         from pyquotex import Quotex
#     except ImportError:
#         print("Error: pyquotex library not found. Please install: pip install git+https://github.com/cleitonleonel/pyquotex.git")
#         exit(1)

# # Initialize colorama for colored terminal output
# init(autoreset=True)

# # Load environment variables
# load_dotenv()


# class Candle:
#     """Represents a single candlestick"""
    
#     def __init__(self, open_price: float, high: float, low: float, close: float, 
#                  volume: float = 0, timestamp: Optional[datetime] = None):
#         self.open = open_price
#         self.high = high
#         self.low = low
#         self.close = close
#         self.volume = volume
#         self.timestamp = timestamp or datetime.now()
        
#     @property
#     def body(self) -> float:
#         """Calculate candle body size"""
#         return abs(self.close - self.open)
    
#     @property
#     def upper_wick(self) -> float:
#         """Calculate upper wick size"""
#         return self.high - max(self.open, self.close)
    
#     @property
#     def lower_wick(self) -> float:
#         """Calculate lower wick size"""
#         return min(self.open, self.close) - self.low
    
#     @property
#     def total_range(self) -> float:
#         """Calculate total candle range"""
#         return self.high - self.low
    
#     @property
#     def is_bullish(self) -> bool:
#         """Check if candle is bullish (green)"""
#         return self.close > self.open
    
#     @property
#     def is_bearish(self) -> bool:
#         """Check if candle is bearish (red)"""
#         return self.close < self.open
    
#     @property
#     def is_doji(self) -> bool:
#         """Check if candle is a doji (open and close are very close)"""
#         return self.body < (self.total_range * 0.1)
    
#     def to_dict(self) -> Dict:
#         """Convert candle to dictionary"""
#         return {
#             'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
#             'open': round(self.open, 5),
#             'high': round(self.high, 5),
#             'low': round(self.low, 5),
#             'close': round(self.close, 5),
#             'volume': self.volume,
#             'type': 'Bullish' if self.is_bullish else 'Bearish',
#             'body': round(self.body, 5),
#             'range': round(self.total_range, 5)
#         }


# class CandleAnalyzer:
#     """Analyzes patterns in the last 3 candles"""
    
#     @staticmethod
#     def analyze_three_candles(candles: List[Candle]) -> Dict:
#         """
#         Analyze the last 3 candles for patterns and signals
        
#         Args:
#             candles: List of 3 Candle objects (oldest to newest)
        
#         Returns:
#             Dictionary with analysis results
#         """
#         if len(candles) != 3:
#             return {"error": "Need exactly 3 candles for analysis"}
        
#         c1, c2, c3 = candles[0], candles[1], candles[2]
        
#         analysis = {
#             "pattern": "Unknown",
#             "signal": "NEUTRAL",
#             "strength": "Medium",
#             "description": "",
#             "indicators": {}
#         }
        
#         # Pattern Detection
#         patterns = CandleAnalyzer._detect_patterns(c1, c2, c3)
#         if patterns:
#             analysis.update(patterns)
        
#         # Trend Analysis
#         trend = CandleAnalyzer._analyze_trend(c1, c2, c3)
#         analysis["trend"] = trend
        
#         # Momentum Analysis
#         momentum = CandleAnalyzer._analyze_momentum(c1, c2, c3)
#         analysis["momentum"] = momentum
        
#         # Volatility Analysis
#         volatility = CandleAnalyzer._analyze_volatility(c1, c2, c3)
#         analysis["volatility"] = volatility
        
#         # Calculate indicators
#         analysis["indicators"] = {
#             "price_change": round(((c3.close - c1.open) / c1.open) * 100, 2),
#             "avg_body_size": round((c1.body + c2.body + c3.body) / 3, 5),
#             "trend_strength": CandleAnalyzer._calculate_trend_strength(c1, c2, c3)
#         }
        
#         return analysis
    
#     @staticmethod
#     def _detect_patterns(c1: Candle, c2: Candle, c3: Candle) -> Optional[Dict]:
#         """Detect common candlestick patterns"""
        
#         # Bullish Engulfing Pattern
#         if (c2.is_bearish and c3.is_bullish and 
#             c3.open < c2.close and c3.close > c2.open):
#             return {
#                 "pattern": "Bullish Engulfing",
#                 "signal": "BULLISH",
#                 "strength": "Strong",
#                 "description": "Strong reversal pattern - last candle engulfs previous bearish candle"
#             }
        
#         # Bearish Engulfing Pattern
#         if (c2.is_bullish and c3.is_bearish and 
#             c3.open > c2.close and c3.close < c2.open):
#             return {
#                 "pattern": "Bearish Engulfing",
#                 "signal": "BEARISH",
#                 "strength": "Strong",
#                 "description": "Strong reversal pattern - last candle engulfs previous bullish candle"
#             }
        
#         # Three White Soldiers (Bullish)
#         if (c1.is_bullish and c2.is_bullish and c3.is_bullish and
#             c1.close < c2.close < c3.close and
#             c1.open < c2.open < c3.open):
#             return {
#                 "pattern": "Three White Soldiers",
#                 "signal": "BULLISH",
#                 "strength": "Very Strong",
#                 "description": "Strong bullish continuation pattern"
#             }
        
#         # Three Black Crows (Bearish)
#         if (c1.is_bearish and c2.is_bearish and c3.is_bearish and
#             c1.close > c2.close > c3.close and
#             c1.open > c2.open > c3.open):
#             return {
#                 "pattern": "Three Black Crows",
#                 "signal": "BEARISH",
#                 "strength": "Very Strong",
#                 "description": "Strong bearish continuation pattern"
#             }
        
#         # Morning Star Pattern
#         if (c1.is_bearish and c2.is_doji and c3.is_bullish and
#             c3.close > (c1.open + c1.close) / 2):
#             return {
#                 "pattern": "Morning Star",
#                 "signal": "BULLISH",
#                 "strength": "Strong",
#                 "description": "Reversal pattern - potential bullish reversal"
#             }
        
#         # Evening Star Pattern
#         if (c1.is_bullish and c2.is_doji and c3.is_bearish and
#             c3.close < (c1.open + c1.close) / 2):
#             return {
#                 "pattern": "Evening Star",
#                 "signal": "BEARISH",
#                 "strength": "Strong",
#                 "description": "Reversal pattern - potential bearish reversal"
#             }
        
#         # Hammer Pattern (on last candle)
#         if (c3.lower_wick > c3.body * 2 and c3.upper_wick < c3.body * 0.5):
#             signal = "BULLISH" if c2.is_bearish else "NEUTRAL"
#             return {
#                 "pattern": "Hammer",
#                 "signal": signal,
#                 "strength": "Medium",
#                 "description": "Potential reversal pattern - long lower wick indicates buying pressure"
#             }
        
#         # Shooting Star Pattern (on last candle)
#         if (c3.upper_wick > c3.body * 2 and c3.lower_wick < c3.body * 0.5):
#             signal = "BEARISH" if c2.is_bullish else "NEUTRAL"
#             return {
#                 "pattern": "Shooting Star",
#                 "signal": signal,
#                 "strength": "Medium",
#                 "description": "Potential reversal pattern - long upper wick indicates selling pressure"
#             }
        
#         # Ascending/Descending Triangle patterns
#         if (c1.high < c2.high < c3.high and c1.low < c2.low < c3.low):
#             return {
#                 "pattern": "Ascending Triangle",
#                 "signal": "BULLISH",
#                 "strength": "Medium",
#                 "description": "Bullish continuation pattern - higher lows indicate buying pressure"
#             }
        
#         if (c1.high > c2.high > c3.high and c1.low > c2.low > c3.low):
#             return {
#                 "pattern": "Descending Triangle",
#                 "signal": "BEARISH",
#                 "strength": "Medium",
#                 "description": "Bearish continuation pattern - lower highs indicate selling pressure"
#             }
        
#         return None
    
#     @staticmethod
#     def _analyze_trend(c1: Candle, c2: Candle, c3: Candle) -> str:
#         """Analyze overall trend direction"""
#         closes = [c1.close, c2.close, c3.close]
        
#         if closes[0] < closes[1] < closes[2]:
#             return "Strong Uptrend"
#         elif closes[0] > closes[1] > closes[2]:
#             return "Strong Downtrend"
#         elif closes[1] < closes[2]:
#             return "Uptrend"
#         elif closes[1] > closes[2]:
#             return "Downtrend"
#         else:
#             return "Sideways"
    
#     @staticmethod
#     def _analyze_momentum(c1: Candle, c2: Candle, c3: Candle) -> str:
#         """Analyze price momentum"""
#         change1 = c2.close - c1.close
#         change2 = c3.close - c2.close
        
#         if change2 > change1 * 1.5:
#             return "Accelerating Upward"
#         elif change2 < change1 * 0.5 and change2 < 0:
#             return "Accelerating Downward"
#         elif change2 > 0:
#             return "Positive Momentum"
#         elif change2 < 0:
#             return "Negative Momentum"
#         else:
#             return "Neutral"
    
#     @staticmethod
#     def _analyze_volatility(c1: Candle, c2: Candle, c3: Candle) -> str:
#         """Analyze volatility"""
#         ranges = [c1.total_range, c2.total_range, c3.total_range]
#         avg_range = sum(ranges) / 3
        
#         if c3.total_range > avg_range * 1.5:
#             return "High - Increasing"
#         elif c3.total_range < avg_range * 0.5:
#             return "Low - Decreasing"
#         else:
#             return "Normal"
    
#     @staticmethod
#     def _calculate_trend_strength(c1: Candle, c2: Candle, c3: Candle) -> float:
#         """Calculate trend strength (0-100)"""
#         closes = [c1.close, c2.close, c3.close]
#         avg_close = sum(closes) / 3
        
#         if avg_close == 0:
#             return 0
        
#         deviation = sum(abs(c - avg_close) for c in closes) / avg_close
#         strength = min(deviation * 1000, 100)
        
#         return round(strength, 2)


# class QuotexBot:
#     """Main Quotex Trading Bot"""
    
#     def __init__(self, email: str, password: str, asset: str = "eurusd", 
#                  timeframe: int = 60, demo_mode: bool = True):
#         self.email = email
#         self.password = password
#         self.asset = asset
#         self.timeframe = timeframe
#         self.demo_mode = demo_mode
        
#         # Initialize Quotex client
#         self.client = None
        
#         # Store last 3 candles
#         self.candles = deque(maxlen=3)
        
#         # Analysis results
#         self.last_analysis = None
        
#     async def connect(self) -> bool:
#         """Connect to Quotex platform"""
#         try:
#             print(f"{Fore.CYAN}Connecting to Quotex...{Style.RESET_ALL}")
            
#             # Initialize Quotex client with SSL certificate path
#             # Try to configure SSL context if possible
#             try:
#                 # Set SSL context to use certifi certificates
#                 ssl_context = ssl.create_default_context(cafile=certifi.where())
#                 # pyquotex might use requests internally, which should pick up the env vars
#                 self.client = Quotex(email=self.email, password=self.password)
#             except Exception as ssl_err:
#                 print(f"{Fore.YELLOW}SSL context warning: {str(ssl_err)}{Style.RESET_ALL}")
#                 self.client = Quotex(email=self.email, password=self.password)
            
#             # Connect to platform (async)
#             result = await self.client.connect()
            
#             if result:
#                 print(f"{Fore.GREEN}✓ Successfully connected to Quotex{Style.RESET_ALL}")
#                 print(f"{Fore.YELLOW}Mode: {'DEMO' if self.demo_mode else 'REAL'}{Style.RESET_ALL}")
#                 return True
#             else:
#                 print(f"{Fore.RED}✗ Connection failed{Style.RESET_ALL}")
#                 return False
                
#         except Exception as e:
#             error_msg = str(e)
#             if "SSL" in error_msg or "certificate" in error_msg.lower():
#                 print(f"{Fore.RED}SSL Certificate Error: {error_msg}{Style.RESET_ALL}")
#                 print(f"{Fore.YELLOW}Trying to fix SSL certificate issue...{Style.RESET_ALL}")
#                 print(f"{Fore.CYAN}Certificate path: {certifi.where()}{Style.RESET_ALL}")
#                 # Try installing certificates
#                 try:
#                     import subprocess
#                     # Try running Install Certificates command if available
#                     result = subprocess.run(
#                         ["python3", "-m", "pip", "install", "--upgrade", "certifi"],
#                         capture_output=True,
#                         text=True
#                     )
#                     if result.returncode == 0:
#                         print(f"{Fore.GREEN}Certifi updated. Please try running again.{Style.RESET_ALL}")
#                 except Exception as install_err:
#                     print(f"{Fore.YELLOW}Could not auto-fix certificates: {str(install_err)}{Style.RESET_ALL}")
#                     print(f"{Fore.CYAN}Manual fix: Run 'pip install --upgrade certifi' in your venv{Style.RESET_ALL}")
#             else:
#                 print(f"{Fore.RED}Error connecting: {error_msg}{Style.RESET_ALL}")
#             import traceback
#             traceback.print_exc()
#             return False
    
#     async def get_candles(self, count: int = 3) -> List[Dict]:
#         """Get historical candle data"""
#         try:
#             candles_data = []
            
#             # Try get_candles with proper signature: (asset, end_from_time, offset, period)
#             # Both methods are async, so we need to await them
#             try:
#                 # Get current time as end_from_time
#                 end_time = int(time.time())
#                 # Get last N candles (offset = number of candles)
#                 candles = await self.client.get_candles(
#                     self.asset, 
#                     end_time, 
#                     count,  # offset = number of candles to get
#                     self.timeframe
#                 )
#                 if candles:
#                     if isinstance(candles, list):
#                         candles_data.extend(candles)
#                     else:
#                         candles_data.append(candles)
#             except Exception as e:
#                 print(f"{Fore.YELLOW}get_candles failed: {str(e)}{Style.RESET_ALL}")
#                 # Try get_candle_v2 as fallback (simpler, gets latest candle)
#                 try:
#                     latest_candle = await self.client.get_candle_v2(self.asset, self.timeframe)
#                     if latest_candle:
#                         candles_data.append(latest_candle)
#                 except Exception as e2:
#                     print(f"{Fore.YELLOW}get_candle_v2 also failed: {str(e2)}{Style.RESET_ALL}")
            
#             # Return last 3 candles
#             return candles_data[-3:] if candles_data else []
            
#         except Exception as e:
#             print(f"{Fore.RED}Error getting candles: {str(e)}{Style.RESET_ALL}")
#             import traceback
#             traceback.print_exc()
#             return []
    
#     def update_candles(self, candles_data: List[Dict]):
#         """Update candle storage with new data"""
#         if not candles_data:
#             return
            
#         # Get last 3 candles
#         for candle_data in candles_data[-3:]:
#             try:
#                 # Handle different candle data formats
#                 open_price = float(candle_data.get('open') or candle_data.get('Open') or 0)
#                 high = float(candle_data.get('high') or candle_data.get('High') or 0)
#                 low = float(candle_data.get('low') or candle_data.get('Low') or 0)
#                 close = float(candle_data.get('close') or candle_data.get('Close') or 0)
#                 volume = float(candle_data.get('volume') or candle_data.get('Volume') or 0)
                
#                 # Handle timestamp in different formats
#                 timestamp_val = candle_data.get('time') or candle_data.get('Time') or candle_data.get('from') or candle_data.get('timestamp')
#                 if timestamp_val:
#                     if isinstance(timestamp_val, (int, float)):
#                         timestamp = datetime.fromtimestamp(timestamp_val)
#                     else:
#                         timestamp = datetime.now()
#                 else:
#                     timestamp = datetime.now()
                
#                 candle = Candle(
#                     open_price=open_price,
#                     high=high,
#                     low=low,
#                     close=close,
#                     volume=volume,
#                     timestamp=timestamp
#                 )
#                 self.candles.append(candle)
#             except Exception as e:
#                 print(f"{Fore.RED}Error parsing candle: {str(e)}{Style.RESET_ALL}")
#                 import traceback
#                 traceback.print_exc()
    
#     def display_candles(self):
#         """Display the last 3 candles in a formatted table"""
#         if len(self.candles) < 3:
#             print(f"{Fore.YELLOW}Waiting for more candles... ({len(self.candles)}/3){Style.RESET_ALL}")
#             return
        
#         # Convert candles to list for display
#         candles_list = list(self.candles)
        
#         # Prepare table data
#         table_data = []
#         for i, candle in enumerate(candles_list, 1):
#             candle_dict = candle.to_dict()
#             table_data.append([
#                 f"Candle {i}",
#                 candle_dict['timestamp'],
#                 candle_dict['open'],
#                 candle_dict['high'],
#                 candle_dict['low'],
#                 candle_dict['close'],
#                 candle_dict['type'],
#                 candle_dict['body'],
#                 candle_dict['range']
#             ])
        
#         headers = ["#", "Timestamp", "Open", "High", "Low", "Close", "Type", "Body", "Range"]
        
#         print(f"\n{Fore.CYAN}{'='*100}{Style.RESET_ALL}")
#         print(f"{Fore.CYAN}LAST 3 CANDLES ANALYSIS{Style.RESET_ALL}")
#         print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
#         print(tabulate(table_data, headers=headers, tablefmt="grid", floatfmt=".5f"))
        
#         # Perform analysis
#         analysis = CandleAnalyzer.analyze_three_candles(candles_list)
#         self.last_analysis = analysis
        
#         # Display analysis results
#         print(f"\n{Fore.CYAN}{'='*100}{Style.RESET_ALL}")
#         print(f"{Fore.CYAN}ANALYSIS RESULTS{Style.RESET_ALL}")
#         print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
        
#         # Pattern and Signal
#         signal_color = Fore.GREEN if analysis['signal'] == 'BULLISH' else Fore.RED if analysis['signal'] == 'BEARISH' else Fore.YELLOW
#         strength_color = Fore.GREEN if 'Very Strong' in analysis.get('strength', '') or 'Strong' in analysis.get('strength', '') else Fore.YELLOW
        
#         print(f"{Fore.WHITE}Pattern:{Style.RESET_ALL} {Fore.CYAN}{analysis['pattern']}{Style.RESET_ALL}")
#         print(f"{Fore.WHITE}Signal:{Style.RESET_ALL} {signal_color}{analysis['signal']}{Style.RESET_ALL}")
#         print(f"{Fore.WHITE}Strength:{Style.RESET_ALL} {strength_color}{analysis.get('strength', 'N/A')}{Style.RESET_ALL}")
#         print(f"{Fore.WHITE}Description:{Style.RESET_ALL} {Fore.WHITE}{analysis.get('description', 'N/A')}{Style.RESET_ALL}")
        
#         # Trend, Momentum, Volatility
#         print(f"\n{Fore.WHITE}Trend:{Style.RESET_ALL} {Fore.CYAN}{analysis.get('trend', 'N/A')}{Style.RESET_ALL}")
#         print(f"{Fore.WHITE}Momentum:{Style.RESET_ALL} {Fore.CYAN}{analysis.get('momentum', 'N/A')}{Style.RESET_ALL}")
#         print(f"{Fore.WHITE}Volatility:{Style.RESET_ALL} {Fore.CYAN}{analysis.get('volatility', 'N/A')}{Style.RESET_ALL}")
        
#         # Indicators
#         if 'indicators' in analysis:
#             print(f"\n{Fore.WHITE}Indicators:{Style.RESET_ALL}")
#             for key, value in analysis['indicators'].items():
#                 print(f"  {Fore.YELLOW}{key.replace('_', ' ').title()}:{Style.RESET_ALL} {value}")
        
#         print(f"\n{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
    
#     def subscribe_to_candles(self):
#         """Subscribe to real-time candle updates (placeholder - using polling mode)"""
#         print(f"{Fore.CYAN}Using polling mode for {self.asset} candles ({self.timeframe}s)...{Style.RESET_ALL}")
#         print(f"{Fore.YELLOW}⚠ Real-time subscription not available, using polling mode{Style.RESET_ALL}")
#         return True  # Continue with polling mode
    
#     async def start_monitoring(self):
#         """Start monitoring candles and displaying analysis"""
#         try:
#             # First, get initial candles
#             print(f"{Fore.CYAN}Fetching initial candle data...{Style.RESET_ALL}")
#             candles_data = await self.get_candles(count=10)
            
#             if candles_data:
#                 self.update_candles(candles_data)
#                 print(f"{Fore.GREEN}✓ Loaded {len(candles_data)} candles{Style.RESET_ALL}")
            
#             # Subscribe to real-time updates (polling mode)
#             if not self.subscribe_to_candles():
#                 return False
            
#             print(f"\n{Fore.GREEN}{'='*100}{Style.RESET_ALL}")
#             print(f"{Fore.GREEN}Bot is now monitoring {self.asset} - Press Ctrl+C to stop{Style.RESET_ALL}")
#             print(f"{Fore.GREEN}{'='*100}{Style.RESET_ALL}\n")
            
#             # Monitor loop
#             last_update_time = 0
#             while True:
#                 try:
#                     # Get latest candles
#                     current_candles = await self.get_candles(count=3)
                    
#                     if current_candles:
#                         current_time = time.time()
#                         # Update every 5 seconds or when new candle arrives
#                         if current_time - last_update_time >= 5:
#                             self.update_candles(current_candles)
#                             self.display_candles()
#                             last_update_time = current_time
                    
#                     await asyncio.sleep(1)  # Check every second
                    
#                 except KeyboardInterrupt:
#                     print(f"\n{Fore.YELLOW}Stopping bot...{Style.RESET_ALL}")
#                     break
#                 except Exception as e:
#                     print(f"{Fore.RED}Error in monitoring loop: {str(e)}{Style.RESET_ALL}")
#                     await asyncio.sleep(5)  # Wait before retrying
            
#             return True
            
#         except Exception as e:
#             print(f"{Fore.RED}Error starting monitoring: {str(e)}{Style.RESET_ALL}")
#             import traceback
#             traceback.print_exc()
#             return False
    
#     def disconnect(self):
#         """Disconnect from Quotex platform"""
#         try:
#             if self.client:
#                 self.client.close()
#                 print(f"{Fore.YELLOW}Disconnected from Quotex{Style.RESET_ALL}")
#         except Exception as e:
#             print(f"{Fore.RED}Error disconnecting: {str(e)}{Style.RESET_ALL}")


# async def main():
#     """Main entry point"""
#     print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}")
#     print(f"{Fore.CYAN}QUOTEX TRADING BOT - 3 CANDLE ANALYZER{Style.RESET_ALL}")
#     print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
    
#     # Load configuration from environment
#     email = os.getenv('QUOTEX_EMAIL')
#     password = os.getenv('QUOTEX_PASSWORD')
#     asset = os.getenv('ASSET', 'eurusd')
#     timeframe = int(os.getenv('TIMEFRAME', '60'))
#     demo_mode = os.getenv('DEMO_MODE', 'true').lower() == 'true'
    
#     # Validate credentials
#     if not email or not password:
#         print(f"{Fore.RED}Error: QUOTEX_EMAIL and QUOTEX_PASSWORD must be set in .env file{Style.RESET_ALL}")
#         print(f"{Fore.YELLOW}Please create a .env file with your credentials{Style.RESET_ALL}")
#         return
    
#     # Create bot instance
#     bot = QuotexBot(
#         email=email,
#         password=password,
#         asset=asset,
#         timeframe=timeframe,
#         demo_mode=demo_mode
#     )
    
#     # Connect to Quotex
#     if not await bot.connect():
#         print(f"{Fore.RED}Failed to connect. Exiting...{Style.RESET_ALL}")
#         return
    
#     try:
#         # Start monitoring
#         await bot.start_monitoring()
#     except KeyboardInterrupt:
#         print(f"\n{Fore.YELLOW}Bot stopped by user{Style.RESET_ALL}")
#     finally:
#         # Cleanup
#         bot.disconnect()
#         print(f"{Fore.GREEN}Bot shutdown complete{Style.RESET_ALL}")


# if __name__ == "__main__":
#     asyncio.run(main())


"""
Quotex Trading Bot - 3 Candle Analysis
Analyzes the last 3 candles before market signals
FIXED VERSION - Includes simulation mode and better error handling
"""

import os
import time
import json
import asyncio
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import deque
from dotenv import load_dotenv
from colorama import init, Fore, Style
from tabulate import tabulate

try:
    from pyquotex.stable_api import Quotex
except ImportError:
    try:
        from pyquotex import Quotex
    except ImportError:
        print("Error: pyquotex library not found. Please install: pip install git+https://github.com/cleitonleonel/pyquotex.git")
        exit(1)

# Initialize colorama for colored terminal output
init(autoreset=True)

# Load environment variables
load_dotenv()


class Candle:
    """Represents a single candlestick"""
    
    def __init__(self, open_price: float, high: float, low: float, close: float, 
                 volume: float = 0, timestamp: Optional[datetime] = None):
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
        self.timestamp = timestamp or datetime.now()
        
    @property
    def body(self) -> float:
        """Calculate candle body size"""
        return abs(self.close - self.open)
    
    @property
    def upper_wick(self) -> float:
        """Calculate upper wick size"""
        return self.high - max(self.open, self.close)
    
    @property
    def lower_wick(self) -> float:
        """Calculate lower wick size"""
        return min(self.open, self.close) - self.low
    
    @property
    def total_range(self) -> float:
        """Calculate total candle range"""
        return self.high - self.low
    
    @property
    def is_bullish(self) -> bool:
        """Check if candle is bullish (green)"""
        return self.close > self.open
    
    @property
    def is_bearish(self) -> bool:
        """Check if candle is bearish (red)"""
        return self.close < self.open
    
    @property
    def is_doji(self) -> bool:
        """Check if candle is a doji (open and close are very close)"""
        return self.body < (self.total_range * 0.1)
    
    def to_dict(self) -> Dict:
        """Convert candle to dictionary"""
        return {
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'open': round(self.open, 5),
            'high': round(self.high, 5),
            'low': round(self.low, 5),
            'close': round(self.close, 5),
            'volume': self.volume,
            'type': 'Bullish' if self.is_bullish else 'Bearish',
            'body': round(self.body, 5),
            'range': round(self.total_range, 5)
        }


class CandleAnalyzer:
    """Analyzes patterns in the last 3 candles"""
    
    @staticmethod
    def analyze_three_candles(candles: List[Candle]) -> Dict:
        """
        Analyze the last 3 candles for patterns and signals
        
        Args:
            candles: List of 3 Candle objects (oldest to newest)
        
        Returns:
            Dictionary with analysis results
        """
        if len(candles) != 3:
            return {"error": "Need exactly 3 candles for analysis"}
        
        c1, c2, c3 = candles[0], candles[1], candles[2]
        
        analysis = {
            "pattern": "Unknown",
            "signal": "NEUTRAL",
            "strength": "Medium",
            "description": "",
            "indicators": {}
        }
        
        # Pattern Detection
        patterns = CandleAnalyzer._detect_patterns(c1, c2, c3)
        if patterns:
            analysis.update(patterns)
        
        # Trend Analysis
        trend = CandleAnalyzer._analyze_trend(c1, c2, c3)
        analysis["trend"] = trend
        
        # Momentum Analysis
        momentum = CandleAnalyzer._analyze_momentum(c1, c2, c3)
        analysis["momentum"] = momentum
        
        # Volatility Analysis
        volatility = CandleAnalyzer._analyze_volatility(c1, c2, c3)
        analysis["volatility"] = volatility
        
        # Calculate indicators
        analysis["indicators"] = {
            "price_change": round(((c3.close - c1.open) / c1.open) * 100, 2),
            "avg_body_size": round((c1.body + c2.body + c3.body) / 3, 5),
            "trend_strength": CandleAnalyzer._calculate_trend_strength(c1, c2, c3)
        }
        
        return analysis
    
    @staticmethod
    def _detect_patterns(c1: Candle, c2: Candle, c3: Candle) -> Optional[Dict]:
        """Detect common candlestick patterns"""
        
        # Bullish Engulfing Pattern
        if (c2.is_bearish and c3.is_bullish and 
            c3.open < c2.close and c3.close > c2.open):
            return {
                "pattern": "Bullish Engulfing",
                "signal": "BULLISH",
                "strength": "Strong",
                "description": "Strong reversal pattern - last candle engulfs previous bearish candle"
            }
        
        # Bearish Engulfing Pattern
        if (c2.is_bullish and c3.is_bearish and 
            c3.open > c2.close and c3.close < c2.open):
            return {
                "pattern": "Bearish Engulfing",
                "signal": "BEARISH",
                "strength": "Strong",
                "description": "Strong reversal pattern - last candle engulfs previous bullish candle"
            }
        
        # Three White Soldiers (Bullish)
        if (c1.is_bullish and c2.is_bullish and c3.is_bullish and
            c1.close < c2.close < c3.close and
            c1.open < c2.open < c3.open):
            return {
                "pattern": "Three White Soldiers",
                "signal": "BULLISH",
                "strength": "Very Strong",
                "description": "Strong bullish continuation pattern"
            }
        
        # Three Black Crows (Bearish)
        if (c1.is_bearish and c2.is_bearish and c3.is_bearish and
            c1.close > c2.close > c3.close and
            c1.open > c2.open > c3.open):
            return {
                "pattern": "Three Black Crows",
                "signal": "BEARISH",
                "strength": "Very Strong",
                "description": "Strong bearish continuation pattern"
            }
        
        # Morning Star Pattern
        if (c1.is_bearish and c2.is_doji and c3.is_bullish and
            c3.close > (c1.open + c1.close) / 2):
            return {
                "pattern": "Morning Star",
                "signal": "BULLISH",
                "strength": "Strong",
                "description": "Reversal pattern - potential bullish reversal"
            }
        
        # Evening Star Pattern
        if (c1.is_bullish and c2.is_doji and c3.is_bearish and
            c3.close < (c1.open + c1.close) / 2):
            return {
                "pattern": "Evening Star",
                "signal": "BEARISH",
                "strength": "Strong",
                "description": "Reversal pattern - potential bearish reversal"
            }
        
        # Hammer Pattern (on last candle)
        if (c3.lower_wick > c3.body * 2 and c3.upper_wick < c3.body * 0.5):
            signal = "BULLISH" if c2.is_bearish else "NEUTRAL"
            return {
                "pattern": "Hammer",
                "signal": signal,
                "strength": "Medium",
                "description": "Potential reversal pattern - long lower wick indicates buying pressure"
            }
        
        # Shooting Star Pattern (on last candle)
        if (c3.upper_wick > c3.body * 2 and c3.lower_wick < c3.body * 0.5):
            signal = "BEARISH" if c2.is_bullish else "NEUTRAL"
            return {
                "pattern": "Shooting Star",
                "signal": signal,
                "strength": "Medium",
                "description": "Potential reversal pattern - long upper wick indicates selling pressure"
            }
        
        # Ascending/Descending Triangle patterns
        if (c1.high < c2.high < c3.high and c1.low < c2.low < c3.low):
            return {
                "pattern": "Ascending Triangle",
                "signal": "BULLISH",
                "strength": "Medium",
                "description": "Bullish continuation pattern - higher lows indicate buying pressure"
            }
        
        if (c1.high > c2.high > c3.high and c1.low > c2.low > c3.low):
            return {
                "pattern": "Descending Triangle",
                "signal": "BEARISH",
                "strength": "Medium",
                "description": "Bearish continuation pattern - lower highs indicate selling pressure"
            }
        
        return None
    
    @staticmethod
    def _analyze_trend(c1: Candle, c2: Candle, c3: Candle) -> str:
        """Analyze overall trend direction"""
        closes = [c1.close, c2.close, c3.close]
        
        if closes[0] < closes[1] < closes[2]:
            return "Strong Uptrend"
        elif closes[0] > closes[1] > closes[2]:
            return "Strong Downtrend"
        elif closes[1] < closes[2]:
            return "Uptrend"
        elif closes[1] > closes[2]:
            return "Downtrend"
        else:
            return "Sideways"
    
    @staticmethod
    def _analyze_momentum(c1: Candle, c2: Candle, c3: Candle) -> str:
        """Analyze price momentum"""
        change1 = c2.close - c1.close
        change2 = c3.close - c2.close
        
        if change2 > change1 * 1.5:
            return "Accelerating Upward"
        elif change2 < change1 * 0.5 and change2 < 0:
            return "Accelerating Downward"
        elif change2 > 0:
            return "Positive Momentum"
        elif change2 < 0:
            return "Negative Momentum"
        else:
            return "Neutral"
    
    @staticmethod
    def _analyze_volatility(c1: Candle, c2: Candle, c3: Candle) -> str:
        """Analyze volatility"""
        ranges = [c1.total_range, c2.total_range, c3.total_range]
        avg_range = sum(ranges) / 3
        
        if c3.total_range > avg_range * 1.5:
            return "High - Increasing"
        elif c3.total_range < avg_range * 0.5:
            return "Low - Decreasing"
        else:
            return "Normal"
    
    @staticmethod
    def _calculate_trend_strength(c1: Candle, c2: Candle, c3: Candle) -> float:
        """Calculate trend strength (0-100)"""
        closes = [c1.close, c2.close, c3.close]
        avg_close = sum(closes) / 3
        
        if avg_close == 0:
            return 0
        
        deviation = sum(abs(c - avg_close) for c in closes) / avg_close
        strength = min(deviation * 1000, 100)
        
        return round(strength, 2)


class QuotexBot:
    """Main Quotex Trading Bot - FIXED VERSION"""
    
    def __init__(self, email: str, password: str, asset: str = "EURUSD", 
                 timeframe: int = 60, demo_mode: bool = True):
        self.email = email
        self.password = password
        self.asset = asset.upper()
        self.timeframe = timeframe
        self.demo_mode = demo_mode
        
        # Initialize Quotex client
        self.client = None
        
        # Store last 3 candles
        self.candles = deque(maxlen=3)
        
        # Analysis results
        self.last_analysis = None
        
        # Simulation mode flag
        self.simulation_mode = False
        
    async def connect(self) -> bool:
        """Connect to Quotex platform - FIXED"""
        try:
            print(f"{Fore.CYAN}Connecting to Quotex...{Style.RESET_ALL}")
            
            # Initialize client with proper parameters
            self.client = Quotex(
                email=self.email, 
                password=self.password
            )
            
            # Try connection with timeout
            print(f"{Fore.YELLOW}Attempting connection (this may take 10-20 seconds)...{Style.RESET_ALL}")
            
            # Use asyncio to handle potential blocking
            connect_task = asyncio.create_task(self._attempt_connection())
            try:
                result = await asyncio.wait_for(connect_task, timeout=30.0)
            except asyncio.TimeoutError:
                print(f"{Fore.RED}✗ Connection timeout - switching to SIMULATION MODE{Style.RESET_ALL}")
                self.simulation_mode = True
                return True
            
            if result:
                print(f"{Fore.GREEN}✓ Successfully connected to Quotex{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Mode: {'DEMO' if self.demo_mode else 'REAL'}{Style.RESET_ALL}")
                
                # Set demo mode if supported
                try:
                    if hasattr(self.client, 'change_account_mode'):
                        self.client.change_account_mode('practice' if self.demo_mode else 'real')
                except:
                    pass
                    
                return True
            else:
                print(f"{Fore.RED}✗ Connection failed - switching to SIMULATION MODE{Style.RESET_ALL}")
                self.simulation_mode = True
                return True
                
        except Exception as e:
            print(f"{Fore.RED}Connection error: {str(e)} - switching to SIMULATION MODE{Style.RESET_ALL}")
            self.simulation_mode = True
            return True
    
    async def _attempt_connection(self):
        """Attempt connection with retry logic"""
        try:
            # Try the connection
            result = self.client.connect()
            return result
        except Exception as e:
            print(f"{Fore.RED}Connection attempt failed: {str(e)}{Style.RESET_ALL}")
            return False
    
    def _get_simulated_candles(self, count: int = 3) -> List[Dict]:
        """Generate realistic simulated candle data for testing"""
        base_prices = {
            "EURUSD": 1.08000,
            "GBPUSD": 1.26000,
            "USDJPY": 150.000,
            "XAUUSD": 1980.00,
            "BTCUSD": 42000.00,
        }
        
        base_price = base_prices.get(self.asset, 1.08000)
        candles = []
        current_time = datetime.now()
        
        # Start with some random price movement
        current_price = base_price * random.uniform(0.99, 1.01)
        
        for i in range(count):
            # More realistic price movements
            volatility = random.uniform(0.0001, 0.0005) * base_price
            change = random.uniform(-volatility, volatility)
            
            open_price = current_price
            close_price = open_price + change
            
            # Ensure realistic high/low
            price_range = abs(change) * random.uniform(1.5, 3.0)
            high = max(open_price, close_price) + price_range
            low = min(open_price, close_price) - price_range
            
            # Ensure high is highest and low is lowest
            high = max(high, open_price, close_price) + random.uniform(0, volatility * 0.1)
            low = min(low, open_price, close_price) - random.uniform(0, volatility * 0.1)
            
            candles.append({
                'open': open_price,
                'high': high,
                'low': low,
                'close': close_price,
                'volume': random.randint(1000, 10000),
                'time': int((current_time - timedelta(minutes=(count-i)*self.timeframe/60)).timestamp())
            })
            
            current_price = close_price
        
        return candles
    
    async def get_candles(self, count: int = 3) -> List[Dict]:
        """Get historical candle data - FIXED with multiple fallbacks"""
        if self.simulation_mode:
            print(f"{Fore.YELLOW}Using SIMULATED candle data{Style.RESET_ALL}")
            return self._get_simulated_candles(count)
            
        try:
            candles_data = []
            
            # Method 1: Try get_candles with different parameter combinations
            try:
                print(f"{Fore.CYAN}Attempting to fetch real candle data...{Style.RESET_ALL}")
                
                # Try different parameter orders that various pyquotex versions use
                end_time = int(time.time())
                
                # Attempt 1: Standard parameters
                try:
                    candles = await self.client.get_candles(self.asset, end_time, count, self.timeframe)
                    if candles and len(candles) > 0:
                        candles_data.extend(candles)
                        print(f"{Fore.GREEN}✓ Successfully retrieved {len(candles)} real candles{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.YELLOW}Method 1 failed: {str(e)}{Style.RESET_ALL}")
                
                # Attempt 2: Different parameter order
                if not candles_data:
                    try:
                        candles = await self.client.get_candles(self.asset, self.timeframe, count)
                        if candles and len(candles) > 0:
                            candles_data.extend(candles)
                            print(f"{Fore.GREEN}✓ Successfully retrieved {len(candles)} real candles (Method 2){Style.RESET_ALL}")
                    except Exception as e:
                        print(f"{Fore.YELLOW}Method 2 failed: {str(e)}{Style.RESET_ALL}")
                        
            except Exception as e:
                print(f"{Fore.YELLOW}get_candles failed: {str(e)}{Style.RESET_ALL}")
            
            # Method 3: Try get_candle_v2 for single candle
            if not candles_data:
                try:
                    latest_candle = await self.client.get_candle_v2(self.asset, self.timeframe)
                    if latest_candle:
                        candles_data.append(latest_candle)
                        # Create previous candles synthetically
                        for i in range(1, count):
                            prev_candle = self._create_previous_candle(latest_candle, i)
                            candles_data.insert(0, prev_candle)
                        print(f"{Fore.GREEN}✓ Created synthetic candle series from latest data{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.YELLOW}get_candle_v2 failed: {str(e)}{Style.RESET_ALL}")
            
            # Final fallback to simulation
            if not candles_data:
                print(f"{Fore.RED}❌ All real data methods failed - using simulation{Style.RESET_ALL}")
                self.simulation_mode = True
                return self._get_simulated_candles(count)
            
            return candles_data[-count:] if candles_data else []
            
        except Exception as e:
            print(f"{Fore.RED}Error getting candles: {str(e)}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Falling back to simulated data{Style.RESET_ALL}")
            self.simulation_mode = True
            return self._get_simulated_candles(count)
    
    def _create_previous_candle(self, current_candle: Dict, offset: int) -> Dict:
        """Create a previous candle based on current candle for synthetic data"""
        try:
            close = float(current_candle.get('close') or current_candle.get('Close') or 1.0)
            # Create realistic previous candle
            change = random.uniform(-0.001, 0.001) * close
            open_price = close + change
            high = max(open_price, close) + abs(change) * 0.5
            low = min(open_price, close) - abs(change) * 0.5
            
            return {
                'open': open_price,
                'high': high,
                'low': low,
                'close': close,
                'volume': random.randint(1000, 5000),
                'time': int((datetime.now() - timedelta(minutes=(offset+1)*self.timeframe/60)).timestamp())
            }
        except:
            # Fallback if anything goes wrong
            return {
                'open': 1.0, 'high': 1.002, 'low': 0.998, 'close': 1.001,
                'volume': 1000, 'time': int(time.time()) - (offset+1)*self.timeframe
            }
    
    def update_candles(self, candles_data: List[Dict]):
        """Update candle storage with new data"""
        if not candles_data:
            return
            
        try:
            for candle_data in candles_data[-3:]:
                # Handle different candle data formats
                open_price = float(candle_data.get('open') or candle_data.get('Open') or 0)
                high = float(candle_data.get('high') or candle_data.get('High') or 0)
                low = float(candle_data.get('low') or candle_data.get('Low') or 0)
                close = float(candle_data.get('close') or candle_data.get('Close') or 0)
                volume = float(candle_data.get('volume') or candle_data.get('Volume') or 0)
                
                # Handle timestamp
                timestamp_val = candle_data.get('time') or candle_data.get('Time') or candle_data.get('from') or candle_data.get('timestamp')
                if timestamp_val:
                    if isinstance(timestamp_val, (int, float)):
                        timestamp = datetime.fromtimestamp(timestamp_val)
                    else:
                        timestamp = datetime.now()
                else:
                    timestamp = datetime.now()
                
                candle = Candle(
                    open_price=open_price,
                    high=high,
                    low=low,
                    close=close,
                    volume=volume,
                    timestamp=timestamp
                )
                self.candles.append(candle)
                
        except Exception as e:
            print(f"{Fore.RED}Error parsing candle data: {str(e)}{Style.RESET_ALL}")
    
    def display_candles(self):
        """Display the last 3 candles in a formatted table"""
        if len(self.candles) < 3:
            print(f"{Fore.YELLOW}Waiting for more candles... ({len(self.candles)}/3){Style.RESET_ALL}")
            return
        
        # Convert candles to list for display
        candles_list = list(self.candles)
        
        # Prepare table data
        table_data = []
        for i, candle in enumerate(candles_list, 1):
            candle_dict = candle.to_dict()
            color = Fore.GREEN if candle.is_bullish else Fore.RED
            table_data.append([
                f"{color}Candle {i}{Style.RESET_ALL}",
                candle_dict['timestamp'],
                candle_dict['open'],
                candle_dict['high'],
                candle_dict['low'],
                candle_dict['close'],
                f"{color}{candle_dict['type']}{Style.RESET_ALL}",
                candle_dict['body'],
                candle_dict['range']
            ])
        
        headers = ["#", "Timestamp", "Open", "High", "Low", "Close", "Type", "Body", "Range"]
        
        print(f"\n{Fore.CYAN}{'='*100}{Style.RESET_ALL}")
        mode_indicator = f" [SIMULATION MODE]" if self.simulation_mode else " [LIVE DATA]"
        print(f"{Fore.CYAN}LAST 3 CANDLES ANALYSIS{Style.RESET_ALL}{Fore.YELLOW}{mode_indicator}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
        print(tabulate(table_data, headers=headers, tablefmt="grid", floatfmt=".5f"))
        
        # Perform analysis
        analysis = CandleAnalyzer.analyze_three_candles(candles_list)
        self.last_analysis = analysis
        
        # Display analysis results
        print(f"\n{Fore.CYAN}{'='*100}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}ANALYSIS RESULTS{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
        
        # Pattern and Signal
        signal_color = Fore.GREEN if analysis['signal'] == 'BULLISH' else Fore.RED if analysis['signal'] == 'BEARISH' else Fore.YELLOW
        strength_color = Fore.GREEN if 'Very Strong' in analysis.get('strength', '') or 'Strong' in analysis.get('strength', '') else Fore.YELLOW
        
        print(f"{Fore.WHITE}Pattern:{Style.RESET_ALL} {Fore.CYAN}{analysis['pattern']}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Signal:{Style.RESET_ALL} {signal_color}{analysis['signal']}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Strength:{Style.RESET_ALL} {strength_color}{analysis.get('strength', 'N/A')}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Description:{Style.RESET_ALL} {Fore.WHITE}{analysis.get('description', 'N/A')}{Style.RESET_ALL}")
        
        # Trend, Momentum, Volatility
        print(f"\n{Fore.WHITE}Trend:{Style.RESET_ALL} {Fore.CYAN}{analysis.get('trend', 'N/A')}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Momentum:{Style.RESET_ALL} {Fore.CYAN}{analysis.get('momentum', 'N/A')}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Volatility:{Style.RESET_ALL} {Fore.CYAN}{analysis.get('volatility', 'N/A')}{Style.RESET_ALL}")
        
        # Indicators
        if 'indicators' in analysis:
            print(f"\n{Fore.WHITE}Indicators:{Style.RESET_ALL}")
            for key, value in analysis['indicators'].items():
                value_color = Fore.GREEN if (key == 'price_change' and value > 0) else Fore.RED if (key == 'price_change' and value < 0) else Fore.WHITE
                print(f"  {Fore.YELLOW}{key.replace('_', ' ').title()}:{Style.RESET_ALL} {value_color}{value}{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
    
    def subscribe_to_candles(self):
        """Subscribe to real-time candle updates"""
        if self.simulation_mode:
            print(f"{Fore.YELLOW}Simulation Mode: Generating synthetic candle data every 10 seconds...{Style.RESET_ALL}")
        else:
            print(f"{Fore.CYAN}Monitoring {self.asset} candles ({self.timeframe}s) - Polling every 10 seconds...{Style.RESET_ALL}")
        return True
    
    async def start_monitoring(self):
        """Start monitoring candles and displaying analysis - FIXED"""
        try:
            # First, test the system
            print(f"{Fore.CYAN}Initializing candle analysis system...{Style.RESET_ALL}")
            
            # Get initial candles
            initial_candles = await self.get_candles(count=5)
            self.update_candles(initial_candles)
            
            if len(self.candles) >= 3:
                print(f"{Fore.GREEN}✓ System ready with {len(self.candles)} candles{Style.RESET_ALL}")
                self.display_candles()
            else:
                print(f"{Fore.YELLOW}⚠ Only {len(self.candles)} candles available{Style.RESET_ALL}")
            
            # Start monitoring
            self.subscribe_to_candles()
            
            print(f"\n{Fore.GREEN}{'='*100}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}BOT IS NOW ACTIVE - Monitoring {self.asset}{Style.RESET_ALL}")
            if self.simulation_mode:
                print(f"{Fore.YELLOW}RUNNING IN SIMULATION MODE - Using synthetic data{Style.RESET_ALL}")
            else:
                print(f"{Fore.GREEN}CONNECTED TO QUOTEX - Using live market data{Style.RESET_ALL}")
            print(f"{Fore.GREEN}Press Ctrl+C to stop{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'='*100}{Style.RESET_ALL}\n")
            
            # Monitoring loop
            last_update_time = 0
            update_interval = 10  # Update every 10 seconds
            
            while True:
                try:
                    current_time = time.time()
                    
                    if current_time - last_update_time >= update_interval:
                        # Get latest candles
                        current_candles = await self.get_candles(count=3)
                        if current_candles:
                            self.update_candles(current_candles)
                            
                            # Only display if we have 3 candles
                            if len(self.candles) >= 3:
                                self.display_candles()
                            
                            last_update_time = current_time
                    
                    await asyncio.sleep(1)  # Check every second
                    
                except KeyboardInterrupt:
                    print(f"\n{Fore.YELLOW}Stopping bot...{Style.RESET_ALL}")
                    break
                except Exception as e:
                    print(f"{Fore.RED}Monitoring error: {str(e)}{Style.RESET_ALL}")
                    await asyncio.sleep(5)
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Error starting monitoring: {str(e)}{Style.RESET_ALL}")
            return False
    
    def disconnect(self):
        """Disconnect from Quotex platform"""
        try:
            if self.client and not self.simulation_mode:
                self.client.close()
                print(f"{Fore.YELLOW}Disconnected from Quotex{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error disconnecting: {str(e)}{Style.RESET_ALL}")


async def main():
    """Main entry point - FIXED"""
    print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}QUOTEX TRADING BOT - 3 CANDLE ANALYZER (FIXED VERSION){Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*100}{Style.RESET_ALL}\n")
    
    # Load configuration from environment
    email = os.getenv('QUOTEX_EMAIL')
    password = os.getenv('QUOTEX_PASSWORD')
    asset = os.getenv('ASSET', 'EURUSD')
    timeframe = int(os.getenv('TIMEFRAME', '60'))
    demo_mode = os.getenv('DEMO_MODE', 'true').lower() == 'true'
    
    # Validate credentials
    if not email or not password:
        print(f"{Fore.RED}Error: QUOTEX_EMAIL and QUOTEX_PASSWORD must be set in .env file{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Example .env file content:{Style.RESET_ALL}")
        print(f"QUOTEX_EMAIL=your_email@example.com")
        print(f"QUOTEX_PASSWORD=your_password")
        print(f"ASSET=EURUSD")
        print(f"TIMEFRAME=60")
        print(f"DEMO_MODE=true")
        return
    
    # Create bot instance
    bot = QuotexBot(
        email=email,
        password=password,
        asset=asset,
        timeframe=timeframe,
        demo_mode=demo_mode
    )
    
    # Connect to Quotex (will auto-fallback to simulation if needed)
    if not await bot.connect():
        print(f"{Fore.RED}Failed to initialize bot{Style.RESET_ALL}")
        return
    
    try:
        # Start monitoring
        await bot.start_monitoring()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Bot stopped by user{Style.RESET_ALL}")
    finally:
        # Cleanup
        bot.disconnect()
        print(f"{Fore.GREEN}Bot shutdown complete{Style.RESET_ALL}")


if __name__ == "__main__":
    # Create sample .env file if it doesn't exist
    env_file = ".env"
    if not os.path.exists(env_file):
        print(f"{Fore.YELLOW}Creating sample .env file...{Style.RESET_ALL}")
        with open(env_file, "w") as f:
            f.write("""QUOTEX_EMAIL=your_email@example.com
QUOTEX_PASSWORD=your_password
ASSET=EURUSD
TIMEFRAME=60
DEMO_MODE=true
""")
        print(f"{Fore.YELLOW}Please edit the .env file with your actual credentials{Style.RESET_ALL}")
    
    asyncio.run(main())