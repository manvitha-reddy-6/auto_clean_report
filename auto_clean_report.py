"""
Data Cleaning & Reporting Automation Script
Run this script to automatically clean data and generate reports
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

class DataAutomation:
    def __init__(self, input_file):
        """Load your data file"""
        print(f"📂 Loading file: {input_file}")
        
        if input_file.endswith('.csv'):
            self.df = pd.read_csv(input_file)
        elif input_file.endswith(('.xlsx', '.xls')):
            self.df = pd.read_excel(input_file)
        else:
            raise ValueError("Please use CSV or Excel file")
        
        self.original_shape = self.df.shape
        self.cleaning_log = []
        print(f"✅ Loaded {self.df.shape[0]} rows, {self.df.shape[1]} columns")
    
    def clean_data(self):
        """Main cleaning function - handles everything"""
        
        # 1. Remove duplicates
        before_dup = len(self.df)
        self.df = self.df.drop_duplicates()
        after_dup = len(self.df)
        self.cleaning_log.append(f"Removed {before_dup - after_dup} duplicate rows")
        
        # 2. Handle missing values
        for col in self.df.columns:
            missing_pct = self.df[col].isnull().mean() * 100
            
            if missing_pct > 0:
                if self.df[col].dtype in ['int64', 'float64']:
                    # Fill numbers with median
                    self.df[col].fillna(self.df[col].median(), inplace=True)
                    self.cleaning_log.append(f"Filled {missing_pct:.1f}% missing in '{col}' with median")
                
                elif self.df[col].dtype == 'object':
                    # Fill text with mode or 'Unknown'
                    fill_value = self.df[col].mode()[0] if len(self.df[col].mode()) > 0 else 'Unknown'
                    self.df[col].fillna(fill_value, inplace=True)
                    self.cleaning_log.append(f"Filled {missing_pct:.1f}% missing in '{col}' with '{fill_value}'")
        
        # 3. Standardize text
        for col in self.df.select_dtypes(include=['object']).columns:
            # Remove extra spaces
            self.df[col] = self.df[col].astype(str).str.strip()
            # Convert to lowercase for consistency
            self.df[col] = self.df[col].str.lower()
            # Replace common variations
            self.df[col] = self.df[col].replace({'yes': 'y', 'no': 'n', 'true': 'y', 'false': 'n'})
            self.cleaning_log.append(f"Standardized text in '{col}'")
        
        print(f"✅ Data cleaning complete!")
        return self
    
    def generate_report(self):
        """Create automated report with visualizations"""
        
        # Create report folder
        report_folder = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.makedirs(report_folder, exist_ok=True)
        
        # 1. Save cleaning summary
        summary_df = pd.DataFrame({
            'Metric': ['Original Rows', 'Cleaned Rows', 'Original Columns', 'Cleaned Columns',
                      'Duplicates Removed', 'Columns with Missing Values'],
            'Value': [self.original_shape[0], self.df.shape[0], 
                     self.original_shape[1], self.df.shape[1],
                     self.original_shape[0] - self.df.shape[0],
                     sum(self.df.isnull().sum() > 0)]
        })
        summary_df.to_csv(f"{report_folder}/cleaning_summary.csv", index=False)
        
        # 2. Create visualizations
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Chart 1: Before vs After cleaning
        axes[0,0].bar(['Before', 'After'], [self.original_shape[0], self.df.shape[0]], 
                      color=['red', 'green'])
        axes[0,0].set_title('Data Size Before vs After Cleaning')
        axes[0,0].set_ylabel('Number of Rows')
        
        # Chart 2: Missing values (if any)
        missing_before = self.df.isnull().sum()
        if missing_before.sum() > 0:
            missing_before[missing_before > 0].plot(kind='bar', ax=axes[0,1], color='orange')
            axes[0,1].set_title('Remaining Missing Values by Column')
            axes[0,1].set_ylabel('Count')
        else:
            axes[0,1].text(0.5, 0.5, 'No Missing Values!', ha='center', va='center', fontsize=14)
            axes[0,1].set_title('Missing Values Status')
        
        # Chart 3: Numerical distributions
        num_cols = self.df.select_dtypes(include=['int64', 'float64']).columns[:3]
        if len(num_cols) > 0:
            for i, col in enumerate(num_cols[:1]):  # Show first numerical column
                self.df[col].hist(bins=30, ax=axes[1,0], alpha=0.7, edgecolor='black')
                axes[1,0].set_title(f'Distribution of {col}')
                axes[1,0].set_xlabel(col)
        
        # Chart 4: Data types summary
        dtype_counts = self.df.dtypes.value_counts()
        axes[1,1].pie(dtype_counts.values, labels=dtype_counts.index, autopct='%1.1f%%')
        axes[1,1].set_title('Data Type Distribution')
        
        plt.suptitle(f'Automated Data Quality Report\n{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                     fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f"{report_folder}/visual_summary.png", dpi=200, bbox_inches='tight')
        plt.close()
        
        # 3. Generate HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Data Cleaning Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 30px; }}
                .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 10px; }}
                .metric {{ background: #ecf0f1; padding: 15px; margin: 10px; border-radius: 8px; display: inline-block; width: 200px; }}
                .metric-value {{ font-size: 28px; font-weight: bold; color: #27ae60; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #3498db; color: white; }}
                .log {{ background: #f9f9f9; padding: 15px; border-left: 4px solid #27ae60; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📊 Automated Data Cleaning Report</h1>
                <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <h2>📈 Key Metrics</h2>
            <div>
                <div class="metric">
                    <div>Original Rows</div>
                    <div class="metric-value">{self.original_shape[0]}</div>
                </div>
                <div class="metric">
                    <div>Cleaned Rows</div>
                    <div class="metric-value">{self.df.shape[0]}</div>
                </div>
                <div class="metric">
                    <div>Rows Removed</div>
                    <div class="metric-value">{self.original_shape[0] - self.df.shape[0]}</div>
                </div>
                <div class="metric">
                    <div>Columns</div>
                    <div class="metric-value">{self.df.shape[1]}</div>
                </div>
            </div>
            
            <h2>🧹 Cleaning Actions Performed</h2>
            <div class="log">
                <ul>
                    {''.join([f'<li>{action}</li>' for action in self.cleaning_log])}
                </ul>
            </div>
            
            <h2>📋 Data Sample (First 10 rows)</h2>
            {self.df.head(10).to_html()}
            
            <h2>📊 Data Info</h2>
            {self.df.describe().to_html()}
            
            <h2>📉 Data Types</h2>
            {pd.DataFrame({'Column': self.df.columns, 'Type': self.df.dtypes.values}).to_html()}
            
            <hr>
            <footer style="text-align: center; margin-top: 30px; color: #7f8c8d;">
                Automated Report Generated by DataCleaningAutomation v1.0
            </footer>
        </body>
        </html>
        """
        
        with open(f"{report_folder}/report.html", 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # 4. Save cleaned data
        cleaned_file = f"{report_folder}/cleaned_data.xlsx"
        with pd.ExcelWriter(cleaned_file, engine='openpyxl') as writer:
            self.df.to_excel(writer, sheet_name='Cleaned Data', index=False)
        
        print(f"\n✅ Report generated in folder: {report_folder}")
        print(f"   - Visual summary: {report_folder}/visual_summary.png")
        print(f"   - HTML report: {report_folder}/report.html")
        print(f"   - Cleaned data: {cleaned_file}")
        
        return report_folder

# Main execution
def main():
    print("="*60)
    print("🚀 DATA CLEANING & REPORTING AUTOMATION")
    print("="*60)
    
    # Option 1: Use sample data
    print("\n📝 Creating sample data for demonstration...")
    
    # Create messy sample data
    np.random.seed(42)
    sample_data = pd.DataFrame({
        'Customer_ID': [1, 2, 2, 3, 4, 4, 4, 5, 6, 6],
        'Name': ['John', ' Mary ', 'mary', 'Bob', 'Alice', 'ALICE', 'ALICE', ' Charlie ', 'David', None],
        'Age': [25, 30, 30, None, 35, 35, 35, 28, None, 28],
        'City': ['NYC', 'LA', 'LA', 'Chicago', None, 'NYC', 'NYC', 'LA', 'Boston', 'Boston'],
        'Sales': [100, 200, 200, 150, 9999, 300, 300, 250, 180, 220],
        'Date': ['2024-01-01', '2024-01-02', '2024-01-02', '2024-01-03', 
                '2024-01-04', '2024-01-04', '2024-01-04', '2024-01-05', '2024-01-06', '2024-01-06']
    })
    
    # Save sample data
    sample_data.to_csv('sample_messy_data.csv', index=False)
    print("✅ Created sample_messy_data.csv with intentional issues:")
    print("   - Duplicate rows")
    print("   - Missing values")
    print("   - Inconsistent text (spaces, case differences)")
    print("   - Outliers (9999 sales)")
    
    # Run automation
    print("\n🔧 Starting automated cleaning...")
    cleaner = DataAutomation('sample_messy_data.csv')
    cleaner.clean_data()
    report_folder = cleaner.generate_report()
    
    print("\n" + "="*60)
    print("🎉 AUTOMATION COMPLETE!")
    print("="*60)
    print(f"\n📁 Check the '{report_folder}' folder for:")
    print("   1. cleaned_data.xlsx - Your clean dataset")
    print("   2. report.html - Interactive web report (open in browser)")
    print("   3. visual_summary.png - Charts and visualizations")
    print("   4. cleaning_summary.csv - Metrics summary")
    
    # Option 2: Use your own file
    print("\n" + "="*60)
    print("💡 To use with YOUR data:")
    print("   Modify the code and replace 'sample_messy_data.csv'")
    print("   with your file name in the line below:")
    print("   cleaner = DataAutomation('your_file.csv')")
    print("="*60)

if __name__ == "__main__":
    main()