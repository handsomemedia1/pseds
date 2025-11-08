"""
PSEDS Master Orchestration Script
Runs and coordinates all PSEDS components.
"""

import os
import sys
import subprocess
import time
import signal
import json
from pathlib import Path
from typing import List, Optional
import threading
from datetime import datetime

# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


class PSEDSOrchestrator:
    """
    Orchestrates all PSEDS components and manages their lifecycle.
    """
    
    def __init__(self):
        self.processes = {}
        # Keep references to any open logfile filehandles so we can close them on shutdown
        self._log_files = {}
        self.running = False
        self.base_dir = Path(__file__).parent
        self.src_dir = self.base_dir / "src"
        self.python_dir = self.src_dir / "python"
        self.ps_dir = self.src_dir / "powershell"
        self.data_dir = self.base_dir / "data"
        
        # Ensure directories exist
        self._setup_directories()
        
    def _setup_directories(self):
        """Create necessary directories."""
        directories = [
            self.data_dir / "baselines",
            self.data_dir / "logs",
            self.data_dir / "models"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def _print_banner(self):
        """Print PSEDS startup banner."""
        banner = f"""
{Colors.OKBLUE}╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║  {Colors.BOLD}PSEDS - Predictive Social Engineering Defense System{Colors.ENDC}{Colors.OKBLUE}             ║
║                                                                       ║
║  {Colors.OKCYAN}Combining behavioral psychology with advanced cybersecurity{Colors.OKBLUE}        ║
║  {Colors.OKCYAN}to predict and prevent social engineering attacks{Colors.OKBLUE}                   ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝{Colors.ENDC}
"""
        print(banner)
    
    def _check_dependencies(self) -> bool:
        """Check if all required dependencies are installed."""
        print(f"\n{Colors.HEADER}Checking dependencies...{Colors.ENDC}")
        
        # Check Python packages
        required_packages = [
            'flask', 'pandas', 'numpy', 'sklearn', 
            'flask_cors', 'dotenv', 'py_ecc'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
                print(f"  {Colors.OKGREEN}✓{Colors.ENDC} {package}")
            except ImportError:
                print(f"  {Colors.FAIL}✗{Colors.ENDC} {package}")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"\n{Colors.FAIL}Missing packages: {', '.join(missing_packages)}{Colors.ENDC}")
            print(f"{Colors.WARNING}Run: pip install -r requirements.txt{Colors.ENDC}")
            return False
        
        # Check PowerShell (Windows only)
        if sys.platform == 'win32':
            try:
                result = subprocess.run(
                    ['powershell', '-Command', '$PSVersionTable.PSVersion.Major'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                ps_version = int(result.stdout.strip())
                if ps_version >= 5:
                    print(f"  {Colors.OKGREEN}✓{Colors.ENDC} PowerShell {ps_version}.x")
                else:
                    print(f"  {Colors.WARNING}⚠{Colors.ENDC} PowerShell {ps_version}.x (5.1+ recommended)")
            except Exception as e:
                print(f"  {Colors.WARNING}⚠{Colors.ENDC} PowerShell check failed: {e}")
        
        print(f"\n{Colors.OKGREEN}All dependencies satisfied!{Colors.ENDC}")
        return True
    
    def start_api_server(self) -> Optional[subprocess.Popen]:
        """Start the Flask API server."""
        print(f"\n{Colors.HEADER}Starting API Server...{Colors.ENDC}")
        
        api_script = self.python_dir / "api_server.py"
        
        if not api_script.exists():
            print(f"{Colors.FAIL}Error: API server script not found at {api_script}{Colors.ENDC}")
            return None
        
        try:
            # Write API server output to a logfile instead of capturing pipes.
            # Capturing stdout/stderr with PIPE without reading can hide errors and
            # make debugging difficult. Using a logfile preserves output for inspection
            # and avoids blocking issues.
            logs_dir = self.data_dir / "logs"
            logs_dir.mkdir(parents=True, exist_ok=True)
            api_log = logs_dir / "api_server.log"
            log_fh = open(api_log, 'a', encoding='utf-8')
            self._log_files['API Server'] = log_fh

            process = subprocess.Popen(
                [sys.executable, str(api_script)],
                stdout=log_fh,
                stderr=subprocess.STDOUT
            )
            
            # Wait a moment to see if it starts successfully
            time.sleep(2)
            if process.poll() is None:
                print(f"{Colors.OKGREEN}✓ API Server started (PID: {process.pid}){Colors.ENDC}")
                return process
            else:
                # If the process exited quickly, show last lines from the logfile to help debug
                try:
                    log_fh.flush()
                    with open(api_log, 'r', encoding='utf-8') as _f:
                        lines = _f.read().splitlines()
                        tail = '\n'.join(lines[-40:]) if lines else '<no log output>'
                    print(f"{Colors.FAIL}✗ API Server failed to start{Colors.ENDC}")
                    print("Last log output:\n" + tail)
                except Exception:
                    print(f"{Colors.FAIL}✗ API Server failed to start (no logfile available){Colors.ENDC}")
                return None
                
        except Exception as e:
            print(f"{Colors.FAIL}Error starting API server: {e}{Colors.ENDC}")
            return None
    
    def start_powershell_monitor(self) -> Optional[subprocess.Popen]:
        """Start PowerShell behavior monitoring (Windows only)."""
        if sys.platform != 'win32':
            print(f"\n{Colors.WARNING}PowerShell monitoring only available on Windows{Colors.ENDC}")
            return None
        
        print(f"\n{Colors.HEADER}Starting PowerShell Monitor...{Colors.ENDC}")
        
        monitor_script = self.ps_dir / "Monitor-UserBehavior.ps1"
        
        if not monitor_script.exists():
            print(f"{Colors.FAIL}Error: Monitor script not found at {monitor_script}{Colors.ENDC}")
            return None
        
        try:
            process = subprocess.Popen(
                [
                    'powershell',
                    '-ExecutionPolicy', 'Bypass',
                    '-File', str(monitor_script),
                    '-IntervalSeconds', '5'
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            time.sleep(1)
            if process.poll() is None:
                print(f"{Colors.OKGREEN}✓ PowerShell Monitor started (PID: {process.pid}){Colors.ENDC}")
                return process
            else:
                print(f"{Colors.FAIL}✗ PowerShell Monitor failed to start{Colors.ENDC}")
                return None
                
        except Exception as e:
            print(f"{Colors.FAIL}Error starting PowerShell monitor: {e}{Colors.ENDC}")
            return None
    
    def start_security_analyzer(self) -> Optional[subprocess.Popen]:
        """Start PowerShell security analyzer (Windows only)."""
        if sys.platform != 'win32':
            return None
        
        print(f"\n{Colors.HEADER}Starting Security Analyzer...{Colors.ENDC}")
        
        analyzer_script = self.ps_dir / "Analyze-SecurityContext.ps1"
        
        if not analyzer_script.exists():
            print(f"{Colors.FAIL}Error: Analyzer script not found at {analyzer_script}{Colors.ENDC}")
            return None
        
        try:
            process = subprocess.Popen(
                [
                    'powershell',
                    '-ExecutionPolicy', 'Bypass',
                    '-File', str(analyzer_script),
                    '-IntervalSeconds', '10'
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            time.sleep(1)
            if process.poll() is None:
                print(f"{Colors.OKGREEN}✓ Security Analyzer started (PID: {process.pid}){Colors.ENDC}")
                return process
            else:
                print(f"{Colors.FAIL}✗ Security Analyzer failed to start{Colors.ENDC}")
                return None
                
        except Exception as e:
            print(f"{Colors.FAIL}Error starting security analyzer: {e}{Colors.ENDC}")
            return None
    
    def monitor_processes(self):
        """Monitor all processes and restart if they crash."""
        while self.running:
            for name, process in list(self.processes.items()):
                if process and process.poll() is not None:
                    print(f"\n{Colors.WARNING}⚠ {name} stopped unexpectedly{Colors.ENDC}")
                    # Could implement auto-restart here
            
            time.sleep(5)
    
    def stop_all(self):
        """Stop all running processes."""
        print(f"\n\n{Colors.WARNING}Stopping all PSEDS components...{Colors.ENDC}")
        
        self.running = False
        
        for name, process in self.processes.items():
            if process and process.poll() is None:
                print(f"  Stopping {name}...")
                try:
                    process.terminate()
                    process.wait(timeout=5)
                    print(f"  {Colors.OKGREEN}✓{Colors.ENDC} {name} stopped")
                except subprocess.TimeoutExpired:
                    print(f"  {Colors.WARNING}⚠{Colors.ENDC} Force killing {name}...")
                    process.kill()
                except Exception as e:
                    print(f"  {Colors.FAIL}✗{Colors.ENDC} Error stopping {name}: {e}")
            # Close any logfile filehandles we opened for this process
            try:
                fh = self._log_files.get(name)
                if fh:
                    fh.close()
            except Exception:
                pass
        
        print(f"\n{Colors.OKGREEN}PSEDS shutdown complete{Colors.ENDC}")
    
    def start(self):
        """Start all PSEDS components."""
        self._print_banner()
        
        # Check dependencies
        if not self._check_dependencies():
            print(f"\n{Colors.FAIL}Cannot start PSEDS due to missing dependencies{Colors.ENDC}")
            return
        
        self.running = True
        
        # Start components
        print(f"\n{Colors.HEADER}═══════════════════════════════════════════════════════════{Colors.ENDC}")
        print(f"{Colors.HEADER}Starting PSEDS Components{Colors.ENDC}")
        print(f"{Colors.HEADER}═══════════════════════════════════════════════════════════{Colors.ENDC}")
        
        # Start API server
        self.processes['API Server'] = self.start_api_server()
        
        # Give API server time to start
        time.sleep(3)
        
        # Start PowerShell components (Windows only)
        if sys.platform == 'win32':
            self.processes['PowerShell Monitor'] = self.start_powershell_monitor()
            time.sleep(1)
            self.processes['Security Analyzer'] = self.start_security_analyzer()
        
        # Print status
        print(f"\n{Colors.HEADER}═══════════════════════════════════════════════════════════{Colors.ENDC}")
        print(f"{Colors.OKGREEN}PSEDS is now running!{Colors.ENDC}")
        print(f"{Colors.HEADER}═══════════════════════════════════════════════════════════{Colors.ENDC}")
        
        active_components = [name for name, proc in self.processes.items() if proc and proc.poll() is None]
        
        print(f"\n{Colors.BOLD}Active Components:{Colors.ENDC}")
        for component in active_components:
            print(f"  {Colors.OKGREEN}●{Colors.ENDC} {component}")
        
        print(f"\n{Colors.BOLD}Access Points:{Colors.ENDC}")
        print(f"  {Colors.OKCYAN}API Server:{Colors.ENDC} http://127.0.0.1:5000")
        print(f"  {Colors.OKCYAN}Health Check:{Colors.ENDC} http://127.0.0.1:5000/health")
        print(f"  {Colors.OKCYAN}System Status:{Colors.ENDC} http://127.0.0.1:5000/status")
        
        print(f"\n{Colors.WARNING}Press Ctrl+C to stop PSEDS{Colors.ENDC}\n")
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
        monitor_thread.start()
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}Received shutdown signal...{Colors.ENDC}")
        finally:
            self.stop_all()


def main():
    """Main entry point."""
    orchestrator = PSEDSOrchestrator()
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        orchestrator.stop_all()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    if hasattr(signal, 'SIGTERM'):
        signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        orchestrator.start()
    except Exception as e:
        print(f"\n{Colors.FAIL}Fatal error: {e}{Colors.ENDC}")
        orchestrator.stop_all()
        sys.exit(1)


if __name__ == "__main__":
    main()
