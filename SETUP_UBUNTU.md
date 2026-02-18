# 🏥 Hospital Dashboard - Ubuntu Setup Guide

## System Requirements

- **OS**: Ubuntu 20.04 LTS or later
- **RAM**: 8 GB minimum (your system has 32 GB ✓)
- **Storage**: 2 GB for installation + database
- **GPU**: Optional (RTX 4080 Super for advanced features)

## Step 1: System Dependencies

Update your system:
```bash
sudo apt update
sudo apt upgrade -y
```

Install Python 3.9+ and pip:
```bash
sudo apt install -y python3.9 python3-pip python3-venv
```

## Step 2: Create Virtual Environment

Create a virtual environment to isolate dependencies:
```bash
python3 -m venv hospital_env
source hospital_env/bin/activate
```

Your terminal should now show `(hospital_env)` prefix.

## Step 3: Install Dependencies

With the virtual environment activated, install all required packages:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- streamlit (web framework)
- cryptography (Fernet encryption)
- werkzeug (password hashing)
- pandas (data manipulation)
- plotly (interactive graphs)

## Step 4: Run the Application

Start the Streamlit app:
```bash
streamlit run app.py
```

You should see output like:
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Open your browser and go to `http://localhost:8501`

## Step 5: First Run

On first run:
1. `hospital.db` will be created (SQLite database)
2. `encryption.key` will be generated (Fernet key)
3. Sample data will be inserted
4. GDPR consent banner will appear

## Login

Use these credentials:
- **Admin**: admin / admin123
- **Doctor**: Dr_Bob / doc123
- **Receptionist**: Alice_recep / rec123

## Accessing Files

### Database
SQLite database file: `hospital.db`
- View with: `sqlite3 hospital.db`
- Or use DB Browser: `sudo apt install sqlitebrowser`

### Encryption Key
`encryption.key` - Keep this safe!
- Do NOT commit to git
- Do NOT share

### Logs
All audit logs are in the database.
- View in admin > Audit Logs
- Or via SQL: `sqlite3 hospital.db "SELECT * FROM logs;"`

## Development Tips

### Restart Without Deleting Data
To restart and keep your database:
```bash
streamlit run app.py
```

### Reset Everything
To reset database and start fresh:
```bash
rm hospital.db encryption.key
streamlit run app.py
```

### Debug Mode
Enable debug logging:
```bash
streamlit run app.py --logger.level=debug
```

### Run on Different Port
Default is 8501. To use port 8080:
```bash
streamlit run app.py --server.port=8080
```

## File Structure on Disk

After first run, your directory will look like:
```
hospital-dashboard/
├── app.py                 (Main app - DO NOT DELETE)
├── database.py           (DB module - DO NOT DELETE)
├── auth.py              (Auth module - DO NOT DELETE)
├── encryption.py        (Encryption - DO NOT DELETE)
├── requirements.txt     (Dependencies - DO NOT DELETE)
├── README.md           (Documentation)
├── .gitignore         (Git ignore rules)
│
├── hospital.db        (DATABASE - Keep safe!)
├── encryption.key     (ENCRYPTION KEY - Keep safe!)
└── patient_data_*.csv (Exported data - Optional)
```

## Database Backups

Manually backup your database:
```bash
# Create backup
cp hospital.db hospital_backup_$(date +%Y%m%d_%H%M%S).db

# Restore backup
cp hospital_backup_*.db hospital.db
```

Or export anonymized data as CSV from admin panel.

## Troubleshooting

### Error: ModuleNotFoundError
Make sure virtual environment is activated:
```bash
source hospital_env/bin/activate
```

### Error: Permission denied on encryption.key
Fix permissions:
```bash
chmod 600 encryption.key
```

### Database locked error
Close all other database connections:
```bash
rm hospital.db
streamlit run app.py
```

### Streamlit not found
Reinstall dependencies:
```bash
pip install -r requirements.txt
```

## Stopping the Application

Press `Ctrl + C` in your terminal.

The database will persist, so your data is safe!

## Advanced: Running with Gunicorn (Production)

For production deployment with multiple workers:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8501 "streamlit run app.py"
```

## Next Steps

1. Explore the dashboard with different user roles
2. Add test patients
3. View anonymized data
4. Check audit logs
5. Export data as CSV
6. Test GDPR features

## Support

- Check README.md for more details
- Review assignment requirements
- Check database schema in database.py
