#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def ensure_database_exists():
    """
    Automatically create MySQL database if it doesn't exist.
    This runs before any Django command to ensure database availability.
    """
    # Only create database for commands that need it
    skip_commands = ['--help', '-h', 'help', 'version', '--version']
    if any(cmd in sys.argv for cmd in skip_commands):
        return
    
    try:
        import mysql.connector
        from mysql.connector import Error
        
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host='127.0.0.1',
            user='root',
            password='root',
            autocommit=True,
            connection_timeout=5
        )
        
        cursor = connection.cursor()
        
        # Check if database exists
        cursor.execute("SHOW DATABASES LIKE 'medibot_db'")
        result = cursor.fetchone()
        
        if not result:
            print("🔧 Creating database 'medibot_db'...")
            cursor.execute("""
                CREATE DATABASE IF NOT EXISTS medibot_db 
                CHARACTER SET utf8mb4 
                COLLATE utf8mb4_unicode_ci
            """)
            print("✓ Database 'medibot_db' created successfully!")
        
        cursor.close()
        connection.close()
        
    except mysql.connector.Error as e:
        # Error code 1049 means database doesn't exist (which we handle)
        # For connection errors, we let Django handle it with better error messages
        if e.errno == 2003:  # Can't connect to MySQL server
            print("\n⚠️  Warning: MySQL server is not running!")
            print("   Start MySQL and try again.\n")
        # Don't block - let Django continue and show its own error if needed
    except ImportError:
        # mysql-connector not installed, let Django handle it
        pass
    except Exception:
        # Any other error, let Django continue
        pass


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medibot.settings')
    
    # Ensure database exists before running Django commands
    ensure_database_exists()
    
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
