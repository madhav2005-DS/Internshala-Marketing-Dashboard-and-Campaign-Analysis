import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import random

DB_NAME = "internshala_marketing.db"

def initialize_database():
    """Creates the database tables if they don't exist"""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS campaigns (
            campaign_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            start_date DATE,
            end_date DATE,
            budget REAL,
            target_audience TEXT,
            status TEXT
        )
        """)
    
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS campaign_metrics (
            metric_id INTEGER PRIMARY KEY,
            campaign_id INTEGER,
            date DATE,
            impressions INTEGER,
            clicks INTEGER,
            conversions INTEGER,
            FOREIGN KEY(campaign_id) REFERENCES campaigns(campaign_id)
        )
        """)
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            client_id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            company TEXT,
            subscription_date DATE,
            last_contact_date DATE,
            campaign_referred_from INTEGER,
            FOREIGN KEY(campaign_referred_from) REFERENCES campaigns(campaign_id)
        )
        """)

def generate_realistic_sample_data():
    """Generates realistic sample data for demonstration purposes"""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        
       
        cursor.execute("DELETE FROM campaigns")
        cursor.execute("DELETE FROM campaign_metrics")
        cursor.execute("DELETE FROM clients")
       
        campaigns = [
            (1, "Summer Internship Drive 2023", "2023-05-15", "2023-07-15", 25000.00, "students", "completed"),
            (2, "Employer Partnership Program", "2023-06-01", "2023-08-31", 35000.00, "employers", "completed"),
            (3, "New Year Career Fair", "2024-01-05", "2024-01-31", 18000.00, "both", "active")
        ]
        
        cursor.executemany(
            "INSERT INTO campaigns VALUES (?, ?, ?, ?, ?, ?, ?)",
            campaigns
        )
        
        for campaign_id, name, start_date, end_date, budget, audience, _ in campaigns:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
         
            day = start
            while day <= end:
                
                if audience == "students":
                    impressions = random.randint(800, 1200)
                    clicks = random.randint(50, 150)
                elif audience == "employers":
                    impressions = random.randint(300, 600)
                    clicks = random.randint(20, 80)
                else: 
                    impressions = random.randint(500, 900)
                    clicks = random.randint(30, 100)
                
                conversions = max(1, int(clicks * random.uniform(0.05, 0.15)))
                
                cursor.execute(
                    "INSERT INTO campaign_metrics VALUES (NULL, ?, ?, ?, ?, ?)",
                    (campaign_id, day.strftime("%Y-%m-%d"), impressions, clicks, conversions)
                )
                day += timedelta(days=1)
        

        for i in range(1, 51):
            if i % 3 == 0:  
                cursor.execute(
                    "INSERT INTO clients VALUES (NULL, ?, ?, ?, ?, ?, ?)",
                    (
                        f"HR Team #{i}",
                        f"hr{i}@company.com",
                        f"TechCorp {chr(64 + (i % 6) + 1)}",
                        (datetime.now() - timedelta(days=random.randint(0, 90))).strftime("%Y-%m-%d"),
                        (datetime.now() - timedelta(days=random.randint(0, 14))).strftime("%Y-%m-%d"),
                        random.choice([1, 2, 3])
                    )
                )
            else: 
                cursor.execute(
                    "INSERT INTO clients VALUES (NULL, ?, ?, ?, ?, ?, ?)",
                    (
                        f"Student {i}",
                        f"student{i}@university.edu",
                        "University",
                        (datetime.now() - timedelta(days=random.randint(0, 120))).strftime("%Y-%m-%d"),
                        (datetime.now() - timedelta(days=random.randint(0, 7))).strftime("%Y-%m-%d"),
                        random.choice([1, 2, 3])
                    )
                )

def analyze_campaigns():
    """Analyzes campaign performance and returns a DataFrame"""
    with sqlite3.connect(DB_NAME) as conn:
        query = """
        SELECT 
            c.campaign_id,
            c.name as campaign_name,
            c.start_date,
            c.end_date,
            c.budget,
            SUM(cm.impressions) as total_impressions,
            SUM(cm.clicks) as total_clicks,
            SUM(cm.conversions) as total_conversions,
            ROUND(SUM(cm.clicks) * 100.0 / SUM(cm.impressions), 2) as ctr,
            ROUND(SUM(cm.conversions) * 100.0 / SUM(cm.clicks), 2) as conversion_rate,
            ROUND(c.budget / SUM(cm.conversions), 2) as cost_per_conversion
        FROM campaigns c
        JOIN campaign_metrics cm ON c.campaign_id = cm.campaign_id
        GROUP BY c.campaign_id
        ORDER BY c.start_date DESC
        """
        return pd.read_sql_query(query, conn)

def get_acquisition_trends():
    """Returns client acquisition trends by month"""
    with sqlite3.connect(DB_NAME) as conn:
        query = """
        SELECT 
            strftime('%Y-%m', subscription_date) as month,
            COUNT(*) as new_clients,
            SUM(CASE WHEN company != 'University' THEN 1 ELSE 0 END) as new_companies,
            SUM(CASE WHEN company = 'University' THEN 1 ELSE 0 END) as new_students
        FROM clients
        GROUP BY month
        ORDER BY month
        """
        return pd.read_sql_query(query, conn)

def main():
    
    initialize_database()
    
   
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM campaigns")
        if cursor.fetchone()[0] == 0:
            generate_realistic_sample_data()
    
    print("=== Internshala Marketing Dashboard ===")
    print("\nCampaign Performance Analysis:")
    print(analyze_campaigns().to_string(index=False))
    
    print("\n\nClient Acquisition Trends:")
    print(get_acquisition_trends().to_string(index=False))
    
    print("\n\nSuggested Actions:")
    print("- Review campaigns with conversion rate below 12%")
    print("- Focus on converting high-CTR campaigns")
    print("- Identify trends in employer vs student acquisition")

if __name__ == "__main__":
    main()
