#!/usr/bin/env python
"""
Professional Face Recognition System Launcher
Author: Angad Kadam
Version: 2.1
Features:
    - Auto-detect virtual environment
    - Auto-install missing dependencies
    - Professional logging system
    - Advanced error handling
    - System health checks
    - No external dependencies required for launcher
"""

import os
import sys
import subprocess
import platform
import importlib
import time
from pathlib import Path
from datetime import datetime

# ==================== BASE CONFIGURATION ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(BASE_DIR, 'venv')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
REQUIREMENTS_FILE = os.path.join(BASE_DIR, 'requirements.txt')

# Create logs directory
os.makedirs(LOGS_DIR, exist_ok=True)

# ==================== SIMPLE LOGGING (No external dependencies) ====================
class SimpleLogger:
    """Simple logging system that doesn't require external packages"""
    
    def __init__(self):
        self.log_file = os.path.join(LOGS_DIR, f'system_{datetime.now().strftime("%Y%m%d")}.log')
        
    def log(self, level, message):
        """Log a message to file and console"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - {level} - {message}"
        
        # Write to file
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry + '\n')
        except:
            pass  # Ignore file write errors
        
        # Print to console with colors
        print(log_entry)
    
    def info(self, message):
        self.log("INFO", message)
    
    def warning(self, message):
        self.log("WARNING", message)
    
    def error(self, message):
        self.log("ERROR", message)
    
    def debug(self, message):
        self.log("DEBUG", message)

# Initialize logger
log = SimpleLogger()

# ==================== COLOR CODES ====================
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# ==================== VIRTUAL ENVIRONMENT MANAGER ====================
class VenvManager:
    """Auto-detect and manage virtual environment"""
    
    def __init__(self):
        self.venv_path = VENV_DIR
        self.in_venv = self._check_in_venv()
        self.venv_python = self._get_venv_python()
    
    def _check_in_venv(self):
        """Check if running inside virtual environment"""
        return hasattr(sys, 'real_prefix') or (
            hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
        )
    
    def _get_venv_python(self):
        """Get path to venv Python executable"""
        if platform.system() == 'Windows':
            python_path = os.path.join(self.venv_path, 'Scripts', 'python.exe')
        else:
            python_path = os.path.join(self.venv_path, 'bin', 'python')
        
        return python_path if os.path.exists(python_path) else sys.executable
    
    def ensure_venv(self):
        """Ensure we're running in virtual environment"""
        if not self.in_venv:
            log.warning("Not running in virtual environment")
            
            if os.path.exists(self.venv_path):
                log.info(f"Virtual environment found at: {self.venv_path}")
                print(f"\n{Colors.YELLOW}Please activate virtual environment:{Colors.END}")
                if platform.system() == 'Windows':
                    print(f"{Colors.CYAN}    {self.venv_path}\\Scripts\\activate{Colors.END}")
                    print(f"{Colors.CYAN}    Then run: python run.py{Colors.END}")
                else:
                    print(f"{Colors.CYAN}    source {self.venv_path}/bin/activate{Colors.END}")
                    print(f"{Colors.CYAN}    Then run: python run.py{Colors.END}")
                return False
            else:
                log.info("No virtual environment found")
                return self._create_venv()
        return True
    
    def _create_venv(self):
        """Create virtual environment"""
        print(f"\n{Colors.YELLOW}Creating virtual environment...{Colors.END}")
        log.info(f"Creating virtual environment at: {self.venv_path}")
        
        try:
            subprocess.run([sys.executable, '-m', 'venv', self.venv_path], check=True)
            log.info("Virtual environment created successfully")
            print(f"{Colors.GREEN}✓ Virtual environment created{Colors.END}")
            print(f"\n{Colors.CYAN}Please activate it:{Colors.END}")
            if platform.system() == 'Windows':
                print(f"{self.venv_path}\\Scripts\\activate")
            else:
                print(f"source {self.venv_path}/bin/activate")
            print(f"{Colors.CYAN}Then run this script again{Colors.END}")
            return False
        except subprocess.CalledProcessError as e:
            log.error(f"Failed to create virtual environment: {e}")
            return False

# ==================== DEPENDENCY MANAGER (No pkg_resources) ====================
class DependencyManager:
    """Auto-install missing dependencies without pkg_resources"""
    
    def __init__(self):
        self.requirements_file = REQUIREMENTS_FILE
        self.required_packages = self._read_requirements()
    
    def _read_requirements(self):
        """Read requirements from file"""
        if not os.path.exists(self.requirements_file):
            # Create default requirements file
            self._create_default_requirements()
        
        with open(self.requirements_file, 'r') as f:
            packages = []
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Handle version specifiers
                    if '==' in line:
                        packages.append(line.split('==')[0])
                    else:
                        packages.append(line)
            return packages
    
    def _create_default_requirements(self):
        """Create default requirements.txt"""
        default_reqs = """opencv-python==4.8.1.78
face-recognition==1.3.0
numpy==1.24.3
mysql-connector-python==8.1.0
pyttsx3==2.90
Pillow==10.0.1
dlib==19.24.2
cmake==3.27.9
"""
        with open(self.requirements_file, 'w') as f:
            f.write(default_reqs)
        log.info("Created default requirements.txt")
    
    def check_dependencies(self):
        """Check if all dependencies are installed by trying to import them"""
        missing = []
        
        # Map package names to import names
        import_map = {
            'opencv-python': 'cv2',
            'face-recognition': 'face_recognition',
            'mysql-connector-python': 'mysql.connector',
            'pyttsx3': 'pyttsx3',
            'Pillow': 'PIL',
            'dlib': 'dlib',
            'cmake': 'cmake',
            'numpy': 'numpy'
        }
        
        for package in self.required_packages:
            import_name = import_map.get(package, package)
            try:
                importlib.import_module(import_name)
                log.debug(f"✓ {package} is installed")
            except ImportError:
                log.debug(f"✗ {package} is missing")
                missing.append(package)
            except Exception as e:
                log.debug(f"? Error checking {package}: {e}")
                missing.append(package)
        
        return missing
    
    def install_dependencies(self, packages):
        """Install missing dependencies"""
        if not packages:
            return True
        
        print(f"\n{Colors.YELLOW}Installing dependencies...{Colors.END}")
        log.info(f"Installing packages: {packages}")
        
        # First, upgrade pip
        try:
            subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'],
                check=True,
                capture_output=True
            )
        except:
            pass  # Ignore pip upgrade failure
        
        # Install packages one by one for better error handling
        success = True
        for package in packages:
            print(f"  Installing {package}...", end='', flush=True)
            try:
                subprocess.run(
                    [sys.executable, '-m', 'pip', 'install', package],
                    check=True,
                    capture_output=True
                )
                print(f"{Colors.GREEN} ✓{Colors.END}")
                log.info(f"Successfully installed {package}")
            except subprocess.CalledProcessError as e:
                print(f"{Colors.RED} ✗{Colors.END}")
                log.error(f"Failed to install {package}: {e}")
                success = False
        
        return success
    
    def ensure_dependencies(self):
        """Ensure all dependencies are installed"""
        print(f"\n{Colors.BOLD}Checking dependencies...{Colors.END}")
        
        missing = self.check_dependencies()
        
        if missing:
            log.warning(f"Missing packages: {missing}")
            
            print(f"\n{Colors.YELLOW}Missing packages found:{Colors.END}")
            for pkg in missing:
                print(f"  • {pkg}")
            
            choice = input(f"\n{Colors.CYAN}Install them now? (y/n): {Colors.END}").strip().lower()
            
            if choice == 'y':
                success = self.install_dependencies(missing)
                if success:
                    print(f"{Colors.GREEN}✓ All dependencies installed successfully{Colors.END}")
                    return True
                else:
                    print(f"{Colors.RED}✗ Some dependencies failed to install{Colors.END}")
                    return False
            else:
                print(f"{Colors.YELLOW}⚠ Some features may not work{Colors.END}")
                return False
        else:
            print(f"{Colors.GREEN}✓ All dependencies satisfied{Colors.END}")
            return True

# ==================== SYSTEM HEALTH CHECK ====================
class SystemHealthChecker:
    """Check system health and requirements"""
    
    @staticmethod
    def check_python_version():
        """Check Python version (3.7+ required)"""
        required_version = (3, 7)
        current_version = sys.version_info[:2]
        
        if current_version < required_version:
            log.error(f"Python {required_version[0]}.{required_version[1]}+ required, found {current_version[0]}.{current_version[1]}")
            return False
        
        log.info(f"Python version: {current_version[0]}.{current_version[1]} ✓")
        return True
    
    @staticmethod
    def check_camera():
        """Check if camera is available"""
        try:
            # Try to import cv2 only if available
            spec = importlib.util.find_spec('cv2')
            if spec is None:
                log.warning("OpenCV not installed, cannot check camera")
                return None
            
            import cv2
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                ret, frame = cap.read()
                cap.release()
                if ret:
                    log.info("Camera detected and working ✓")
                    return True
            log.warning("Camera not accessible")
            return False
        except Exception as e:
            log.error(f"Camera check failed: {e}")
            return False
    
    @staticmethod
    def check_mysql():
        """Check MySQL connection"""
        try:
            spec = importlib.util.find_spec('mysql.connector')
            if spec is None:
                log.warning("MySQL connector not installed")
                return None
            
            import mysql.connector
            try:
                conn = mysql.connector.connect(
                    host='localhost',
                    user='root',
                    password='Angadkadam07@',
                    connection_timeout=5
                )
                conn.close()
                log.info("MySQL connection successful ✓")
                return True
            except Exception as e:
                log.error(f"MySQL connection failed: {e}")
                return False
        except ImportError:
            log.warning("MySQL connector not installed")
            return None
    
    @staticmethod
    def check_disk_space():
        """Check available disk space"""
        try:
            import shutil
            total, used, free = shutil.disk_usage(BASE_DIR)
            free_gb = free // (2**30)
            
            if free_gb < 1:
                log.warning(f"Low disk space: {free_gb}GB free")
                return False
            
            log.info(f"Disk space: {free_gb}GB free ✓")
            return True
        except Exception as e:
            log.error(f"Disk space check failed: {e}")
            return True  # Non-critical, continue

# ==================== ENHANCED RUN MODULE ====================
def run_module(module_name, script_name):
    """Run a specific module with proper error handling"""
    print(f"\n{Colors.BOLD}▶ Starting {module_name}...{Colors.END}")
    log.info(f"Starting module: {module_name} ({script_name})")
    
    script_path = os.path.join(BASE_DIR, script_name)
    
    if not os.path.exists(script_path):
        log.error(f"Script not found: {script_path}")
        print(f"{Colors.RED}✗ Script not found: {script_name}{Colors.END}")
        input("\nPress Enter to continue...")
        return
    
    try:
        # Run with current Python executable
        result = subprocess.run(
            [sys.executable, script_path],
            check=False
        )
        
        if result.returncode != 0:
            log.warning(f"{module_name} exited with code {result.returncode}")
            print(f"\n{Colors.YELLOW}⚠ {module_name} exited with code {result.returncode}{Colors.END}")
        
    except FileNotFoundError as e:
        log.error(f"Failed to run {module_name}: {e}")
        print(f"{Colors.RED}✗ Failed to run: {e}{Colors.END}")
    except KeyboardInterrupt:
        log.info(f"{module_name} interrupted by user")
        print(f"\n{Colors.YELLOW}⚠ Returned to main menu{Colors.END}")
    except Exception as e:
        log.error(f"Unexpected error in {module_name}: {e}")
        print(f"{Colors.RED}✗ Unexpected error: {e}{Colors.END}")
    
    input("\nPress Enter to continue...")

# ==================== ENHANCED QUICK START ====================
def quick_start():
    """Enhanced quick start with health checks"""
    print(f"\n{Colors.BOLD}{Colors.GREEN}🚀 QUICK START MODE{Colors.END}")
    log.info("Starting quick start mode")
    
    # Step 1: System Health Check
    print(f"\n{Colors.BOLD}Step 1: System Health Check{Colors.END}")
    health = SystemHealthChecker()
    
    health.check_python_version()
    health.check_disk_space()
    health.check_camera()
    health.check_mysql()
    
    # Step 2: Setup Database
    print(f"\n{Colors.BOLD}Step 2: Database Setup{Colors.END}")
    if not setup_database():
        print(f"{Colors.YELLOW}⚠ Database setup incomplete{Colors.END}")
        if input("\nContinue anyway? (y/n): ").strip().lower() != 'y':
            return
    
    # Step 3: Check for existing faces
    print(f"\n{Colors.BOLD}Step 3: Face Data Check{Colors.END}")
    encodings_file = os.path.join(BASE_DIR, "models", "face_encodings.pkl")
    
    if not os.path.exists(encodings_file):
        log.info("No existing faces found")
        print(f"\n{Colors.YELLOW}⚠ No faces found in database!{Colors.END}")
        print("You need to add faces first.")
        
        print("\nOptions:")
        print("1. Add faces now (recommended)")
        print("2. Skip and start recognition (unknown faces only)")
        print("3. Cancel")
        
        choice = input(f"\n{Colors.CYAN}Enter choice (1-3): {Colors.END}").strip()
        
        if choice == '1':
            log.info("User chose to add faces")
            run_module("Face Capture", "capture_faces.py")
        elif choice == '2':
            log.info("User chose to skip face addition")
            print(f"\n{Colors.YELLOW}Starting recognition with no known faces{Colors.END}")
        else:
            log.info("Quick start cancelled")
            return
    
    # Step 4: Start Recognition
    print(f"\n{Colors.BOLD}Step 4: Starting Face Recognition{Colors.END}")
    log.info("Starting face recognition")
    print(f"\n{Colors.GREEN}Press 'q' to quit recognition{Colors.END}\n")
    
    time.sleep(1)
    subprocess.run([sys.executable, os.path.join(BASE_DIR, "recognize_faces.py")])

# ==================== DATABASE SETUP ====================
def setup_database():
    """Professional database setup with error handling"""
    print(f"\n{Colors.BOLD}Setting up MySQL database...{Colors.END}")
    log.info("Starting database setup")
    
    try:
        # Check if mysql connector is available
        spec = importlib.util.find_spec('mysql.connector')
        if spec is None:
            print(f"{Colors.YELLOW}MySQL connector not installed. Install it first.{Colors.END}")
            return False
        
        import mysql.connector
        from mysql.connector import Error
        
        # Try to connect
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Angadkadam07@',
            connection_timeout=10
        )
        
        cursor = conn.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS face_recognition_db")
        cursor.execute("USE face_recognition_db")
        
        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP NULL,
                visit_count INT DEFAULT 0,
                total_samples INT DEFAULT 0
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS face_encodings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                encoding BLOB NOT NULL,
                image_path VARCHAR(255),
                captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        log.info("Database setup completed successfully")
        print(f"{Colors.GREEN}✓ Database setup complete!{Colors.END}")
        return True
        
    except ImportError:
        log.error("MySQL connector not installed")
        print(f"{Colors.RED}✗ MySQL connector not installed{Colors.END}")
        return False
    except Error as e:
        log.error(f"Database setup failed: {e}")
        print(f"{Colors.RED}✗ Database setup failed: {e}{Colors.END}")
        
        if "Access denied" in str(e):
            print(f"\n{Colors.YELLOW}Tips:{Colors.END}")
            print("• Check MySQL is running")
            print("• Verify username/password")
            print("• Ensure MySQL allows connections")
        
        return False
    except Exception as e:
        log.error(f"Unexpected error in database setup: {e}")
        print(f"{Colors.RED}✗ Unexpected error: {e}{Colors.END}")
        return False

# ==================== VIEW STATISTICS ====================
def view_statistics():
    """View system statistics"""
    print(f"\n{Colors.BOLD}📊 SYSTEM STATISTICS{Colors.END}")
    log.info("Viewing system statistics")
    
    try:
        spec = importlib.util.find_spec('mysql.connector')
        if spec is None:
            print(f"{Colors.YELLOW}MySQL connector not installed{Colors.END}")
            input("\nPress Enter to continue...")
            return
        
        import mysql.connector
        
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Angadkadam07@',
            database='face_recognition_db'
        )
        
        cursor = conn.cursor(dictionary=True)
        
        # User statistics
        cursor.execute("""
            SELECT 
                name,
                visit_count,
                total_samples,
                last_seen,
                created_at
            FROM users 
            ORDER BY visit_count DESC
        """)
        
        users = cursor.fetchall()
        
        print(f"\n{Colors.CYAN}User Statistics:{Colors.END}")
        print("=" * 80)
        
        if users:
            for user in users:
                print(f"\n{Colors.BOLD}📁 {user['name']}{Colors.END}")
                print(f"  ├─ Visits: {user['visit_count']}")
                print(f"  ├─ Face Samples: {user['total_samples']}")
                print(f"  ├─ First Seen: {user['created_at']}")
                
                if user['last_seen']:
                    print(f"  └─ Last Seen: {user['last_seen']}")
        else:
            print("No users found in database")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        log.error(f"Failed to get statistics: {e}")
        print(f"{Colors.RED}✗ Failed to get statistics: {e}{Colors.END}")
    
    input("\nPress Enter to continue...")

# ==================== BANNER ====================
def print_banner():
    """Print professional banner"""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}╔══════════════════════════════════════════════════════════════════╗
║                                                                      ║
║     🚀 SMART FACE RECOGNITION SYSTEM v2.1                           ║
║                    Author: Angad Kadam                              ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  🌟 Features:                                                        ║
║  • Auto venv detection                                              ║
║  • Auto dependency installation                                     ║
║  • Professional logging                                             ║
║  • System health monitoring                                         ║
║  • Real-time voice feedback                                         ║
║  • Multi-face capture (10 photos)                                   ║
║  • MySQL database integration                                       ║
╚══════════════════════════════════════════════════════════════════════╝{Colors.END}

{Colors.YELLOW}Working Directory:{Colors.END} {BASE_DIR}
{Colors.YELLOW}Python Version:{Colors.END} {sys.version_info.major}.{sys.version_info.minor}
{Colors.YELLOW}Log File:{Colors.END} {os.path.join(LOGS_DIR, f'system_{datetime.now().strftime("%Y%m%d")}.log')}
"""
    print(banner)

# ==================== MAIN FUNCTION ====================
def main():
    """Main function with professional features"""
    # Clear screen
    os.system('cls' if platform.system() == 'Windows' else 'clear')
    
    # Print banner
    print_banner()
    
    # Log system start
    log.info("="*60)
    log.info("FACE RECOGNITION SYSTEM STARTED")
    log.info(f"Working directory: {BASE_DIR}")
    log.info("="*60)
    
    # Check virtual environment
    venv_manager = VenvManager()
    if not venv_manager.ensure_venv():
        input("\nPress Enter to exit...")
        return
    
    # Check and install dependencies
    dep_manager = DependencyManager()
    dep_manager.ensure_dependencies()
    
    # Main menu loop
    while True:
        print(f"\n{Colors.BOLD}{Colors.CYAN}MAIN MENU:{Colors.END}")
        print("=" * 60)
        print(f"  {Colors.GREEN}1.{Colors.END} 🚀 QUICK START - Run everything")
        print(f"  {Colors.GREEN}2.{Colors.END} 📸 Capture Faces (Add new people)")
        print(f"  {Colors.GREEN}3.{Colors.END} 🎯 Real-time Recognition")
        print(f"  {Colors.GREEN}4.{Colors.END} 🔧 Train/Manage Model")
        print(f"  {Colors.GREEN}5.{Colors.END} 📊 View Statistics")
        print(f"  {Colors.GREEN}6.{Colors.END} 🗄️ Setup Database")
        print(f"  {Colors.GREEN}7.{Colors.END} 🔍 System Health Check")
        print(f"  {Colors.GREEN}8.{Colors.END} ❌ Exit")
        print("=" * 60)
        
        choice = input(f"\n{Colors.CYAN}Enter your choice (1-8): {Colors.END}").strip()
        
        if choice == '1':
            quick_start()
        elif choice == '2':
            run_module("Face Capture", "capture_faces.py")
        elif choice == '3':
            run_module("Face Recognition", "recognize_faces.py")
        elif choice == '4':
            run_module("Model Training", "train_model.py")
        elif choice == '5':
            view_statistics()
        elif choice == '6':
            setup_database()
        elif choice == '7':
            print(f"\n{Colors.BOLD}🔍 SYSTEM HEALTH CHECK{Colors.END}")
            health = SystemHealthChecker()
            health.check_python_version()
            health.check_disk_space()
            health.check_camera()
            health.check_mysql()
            input("\nPress Enter to continue...")
        elif choice == '8':
            log.info("System shutdown by user")
            print(f"\n{Colors.GREEN}👋 Goodbye!{Colors.END}")
            sys.exit(0)
        else:
            print(f"{Colors.RED}Invalid choice!{Colors.END}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.GREEN}👋 Goodbye!{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}❌ Fatal error: {e}{Colors.END}")
        input("\nPress Enter to exit...")
        sys.exit(1)