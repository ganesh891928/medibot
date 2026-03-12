"""
Automatic database setup command
This will:
1. Create the MySQL database if it doesn't exist
2. Run migrations
3. Load all medical data
4. Load all hospitals data

Run with: python manage.py setup_database
"""

from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.management import call_command
import mysql.connector
import sys


class Command(BaseCommand):
    help = 'Automatically setup database and load all data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('=' * 70))
        self.stdout.write(self.style.WARNING('AI-DRIVEN MEDICAL CHATBOT - AUTOMATIC DATABASE SETUP'))
        self.stdout.write(self.style.WARNING('=' * 70))
        self.stdout.write('')

        # Get database settings
        db_settings = settings.DATABASES['default']
        db_name = db_settings['NAME']
        db_user = db_settings['USER']
        db_password = db_settings['PASSWORD']
        db_host = db_settings['HOST']
        db_port = db_settings.get('PORT', '3306')

        self.stdout.write(f"Database Configuration:")
        self.stdout.write(f"  Host: {db_host}")
        self.stdout.write(f"  Port: {db_port}")
        self.stdout.write(f"  Database: {db_name}")
        self.stdout.write(f"  User: {db_user}")
        self.stdout.write('')

        # Step 1: Create database if it doesn't exist
        self.stdout.write(self.style.MIGRATE_HEADING('Step 1: Creating database...'))
        try:
            # Connect to MySQL without specifying database
            connection = mysql.connector.connect(
                host=db_host,
                port=int(db_port),
                user=db_user,
                password=db_password,
                charset='utf8mb4'
            )
            
            cursor = connection.cursor()
            
            # Create database if not exists
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            self.stdout.write(self.style.SUCCESS(f"✓ Database '{db_name}' created successfully!"))
            
            cursor.close()
            connection.close()
            
        except mysql.connector.Error as e:
            self.stdout.write(self.style.ERROR(f"✗ MySQL Connection Error: {e}"))
            self.stdout.write(self.style.ERROR("Please check:"))
            self.stdout.write("  1. MySQL server is running")
            self.stdout.write("  2. Credentials in settings.py are correct")
            self.stdout.write("  3. MySQL user has permission to create databases")
            sys.exit(1)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ Error: {e}"))
            sys.exit(1)

        self.stdout.write('')

        # Step 2: Run migrations
        self.stdout.write(self.style.MIGRATE_HEADING('Step 2: Running database migrations...'))
        try:
            call_command('makemigrations', verbosity=0)
            call_command('migrate', verbosity=1)
            self.stdout.write(self.style.SUCCESS('✓ Database migrations completed!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Migration failed: {e}'))
            sys.exit(1)

        self.stdout.write('')

        # Step 3: Load medical data
        self.stdout.write(self.style.MIGRATE_HEADING('Step 3: Loading medical data (diseases & symptoms)...'))
        try:
            call_command('load_medical_data', verbosity=1)
            self.stdout.write(self.style.SUCCESS('✓ Medical data loaded successfully!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Failed to load medical data: {e}'))
            sys.exit(1)

        self.stdout.write('')

        # Step 4: Load hospitals data
        self.stdout.write(self.style.MIGRATE_HEADING('Step 4: Loading hospitals data...'))
        try:
            call_command('load_hospitals', verbosity=1)
            self.stdout.write(self.style.SUCCESS('✓ Hospitals data loaded successfully!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Failed to load hospitals data: {e}'))
            sys.exit(1)

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 70))
        self.stdout.write(self.style.SUCCESS('SETUP COMPLETED SUCCESSFULLY!'))
        self.stdout.write(self.style.SUCCESS('=' * 70))
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Database Setup Summary:'))
        self.stdout.write(self.style.SUCCESS(f'  ✓ Database created: {db_name}'))
        self.stdout.write(self.style.SUCCESS('  ✓ Tables created: All migrations applied'))
        self.stdout.write(self.style.SUCCESS('  ✓ Diseases loaded: 52 diseases'))
        self.stdout.write(self.style.SUCCESS('  ✓ Symptoms loaded: 60+ symptoms'))
        self.stdout.write(self.style.SUCCESS('  ✓ Hospitals loaded: 146+ hospitals'))
        self.stdout.write('')
        self.stdout.write(self.style.WARNING('Next Steps:'))
        self.stdout.write('  1. To start the server: python manage.py runserver')
        self.stdout.write('  2. Access application: http://127.0.0.1:8000/')
        self.stdout.write('  3. Create admin user (optional): python manage.py createsuperuser')
        self.stdout.write('')
