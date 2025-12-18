# from flask import Flask, request, jsonify
# import pandas as pd

# app = Flask(__name__)

# # @app.route("/get-user/")
# # def home():
# #     return "Home"

# # Loading file into memory
# CSV_FILE = 'telegram_data.csv'

# # Loading the data once when the app starts
# try:
#     df = pd.read_csv(CSV_FILE)
#     print(f"CSV loaded successfully! Rows: {len(df)}, Columns: {len(df.columns)}")
#     print(f"Column names: {list(df.columns)}")
# except Exception as e:
#     print(f"Error loading CSV: {e}")
#     df = pd.DataFrame()

#     # Routing to get all the colunmn names
#     @app.route('/columns', methods=['GET'])
#     def get_columns():
#         """Returns all column names in the CSV"""
#         return jsonify({
#             'columns': list(df.columns),
#             'total_rows': len(df)
#         })
    
# # Routing to get all data (with pagination)
# @app.route('/data', methods=['GET'])
# def get_all_data():
#     """Returns all data with optional pagination"""
#     # Get pagination parameters
#     page = request.args.get('page', 1, type=int)
#     per_page = request.args.get(';per_page', 100, type=int)

#     start = (page - 1) * per_page
#     end = start + per_page

#     data = df.iloc[start:end].to_dict(orient='records')

#     return jsonify({
#         'page': page,
#         'per-page': per_page,
#         'total_rows': len(df),
#         'total_pages': (len(df) + per_page - 1) // per_page,
#         'data': data
#     })

# # Routing to get stats about a column
# @app.route('/data/<int:index>', methods=['GET'])
# def get_row(index):
#     if index < 0 or index >= len(df):
#         return jsonify({'error': 'Index out of range'}), 404
    
#     row = df.iloc[index].to_dict()
#     return jsonify(row)

# # Routing to search Data
# @app.route('/search', methods=['GET'])
# def search_data():
#     """Search for data in a specific column"""
#     column = request.args.get('column')
#     value = request.args.get('value')
    
#     if not column or column not in df.columns:
#         return jsonify({'error': 'Invalid column name'}), 400
    
#     # search for matching rows
#     results = df[df[column].astype(str).str.contains(value, case=False, na=False)]

#     return jsonify({
#         'matches': len(results),
#         'data': results.to_dict(orient='records')
#     })

# # Route to filter data
# @app.route('/filter', methods=['POST'])
# def filter_data():
#     """Filter data based on multiple conditions"""
#     filters = request.get_json()

#     filtered_df = df.copy()

#     for column, value in filters.items():
#         if column in df.columns:
#             filtered_df = filtered_df[filtered_df[column] == value]
    
#     return jsonify({
#         'matches': len(filtered_df),
#         'data': filtered_df.to_dict(orient='records')
#     })

# # Route to get statistivs about a column
# @app.route('/stat/<column>', methods= ['GET'])
# def get_stats(column):
#     """Get statistics for a specific column"""
#     if column not in df.columns:
#         return jsonify({'error': 'Column not found'}), 404
    
#     stats = {
#         'column': column,
#         'unique_values': int(df[column].nunique()),
#         'null_count': int(df[column].isnull().sum())
#     }

#     # Add numeric statistics if applicable
#     if pd.api.types.is_numeric_dtype(df[column]):
#         stats['min'] = float(df[column].min())
#         stats['max'] = float(df[column].max())
#         stats['mean'] = float(df[column].median())

#     return jsonify(stats)



# if __name__ == '__main__':
#     app.run(debug=True, host='127.0.0.1', port=5000)

import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# Database file path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(SCRIPT_DIR, 'telegram_data.db')

print(f"Using database: {DB_FILE}")

# Helper function to connect to database
def get_db_connection():
    """Create a connection to the SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

# Verify database on startup
try:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM telegram_users")
    total_rows = cursor.fetchone()[0]
    cursor.execute("PRAGMA table_info(telegram_users)")
    columns = [row[1] for row in cursor.fetchall()]
    conn.close()
    
    print(f"✓ Database loaded successfully!")
    print(f"✓ Total rows: {total_rows:,}")
    print(f"✓ Columns: {columns}")
except Exception as e:
    print(f"✗ Error connecting to database: {e}")

# Route to get all column names and row count
@app.route('/columns', methods=['GET'])
def get_columns():
    """Returns all column names and total row count"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get total count
    cursor.execute("SELECT COUNT(*) FROM telegram_users")
    total_rows = cursor.fetchone()[0]
    
    # Get column names
    cursor.execute("PRAGMA table_info(telegram_users)")
    columns = [row[1] for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'columns': columns,
        'total_rows': total_rows
    })

# Route to get paginated data
@app.route('/data', methods=['GET'])
def get_all_data():
    """Returns paginated data"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 100, type=int)
    
    # Calculate offset
    offset = (page - 1) * per_page
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get total count
    cursor.execute("SELECT COUNT(*) FROM telegram_users")
    total_rows = cursor.fetchone()[0]
    
    # Get paginated data
    cursor.execute(
        "SELECT * FROM telegram_users LIMIT ? OFFSET ?",
        (per_page, offset)
    )
    rows = cursor.fetchall()
    conn.close()
    
    # Convert to list of dictionaries
    data = [dict(row) for row in rows]
    
    return jsonify({
        'page': page,
        'per_page': per_page,
        'total_rows': total_rows,
        'total_pages': (total_rows + per_page - 1) // per_page,
        'data': data
    })

# Route to get specific row by rowid
@app.route('/data/<int:row_id>', methods=['GET'])
def get_row(row_id):
    """Returns a specific row by its rowid"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM telegram_users WHERE rowid = ?", (row_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row is None:
        return jsonify({'error': 'Row not found'}), 404
    
    return jsonify(dict(row))

# Route to search by column value
@app.route('/search', methods=['GET'])
def search_data():
    """Search for data in a specific column"""
    column = request.args.get('column')
    value = request.args.get('value')
    limit = request.args.get('limit', 1000, type=int)  # Limit results
    
    if not column:
        return jsonify({'error': 'Column parameter required'}), 400
    
    # Validate column name (prevent SQL injection)
    valid_columns = ['account_id', 'phone', 'username', 'first_name', 'last_name']
    if column not in valid_columns:
        return jsonify({'error': 'Invalid column name'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Use LIKE for partial matching
    query = f"SELECT * FROM telegram_users WHERE {column} LIKE ? LIMIT ?"
    cursor.execute(query, (f'%{value}%', limit))
    rows = cursor.fetchall()
    
    # Get total count of matches
    count_query = f"SELECT COUNT(*) FROM telegram_users WHERE {column} LIKE ?"
    cursor.execute(count_query, (f'%{value}%',))
    total_matches = cursor.fetchone()[0]
    
    conn.close()
    
    data = [dict(row) for row in rows]
    
    return jsonify({
        'matches': total_matches,
        'returned': len(data),
        'limit': limit,
        'data': data
    })

# Route to search by exact match
@app.route('/search/exact', methods=['GET'])
def search_exact():
    """Search for exact matches in a column"""
    column = request.args.get('column')
    value = request.args.get('value')
    
    if not column or not value:
        return jsonify({'error': 'Column and value parameters required'}), 400
    
    valid_columns = ['account_id', 'phone', 'username', 'first_name', 'last_name']
    if column not in valid_columns:
        return jsonify({'error': 'Invalid column name'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = f"SELECT * FROM telegram_users WHERE {column} = ?"
    cursor.execute(query, (value,))
    rows = cursor.fetchall()
    conn.close()
    
    data = [dict(row) for row in rows]
    
    return jsonify({
        'matches': len(data),
        'data': data
    })

# Route to filter with multiple conditions
@app.route('/filter', methods=['POST'])
def filter_data():
    """Filter data with multiple conditions"""
    filters = request.get_json()
    limit = filters.pop('limit', 1000) if 'limit' in filters else 1000
    
    if not filters:
        return jsonify({'error': 'No filters provided'}), 400
    
    valid_columns = ['account_id', 'phone', 'username', 'first_name', 'last_name']
    
    # Build WHERE clause
    where_clauses = []
    params = []
    
    for column, value in filters.items():
        if column in valid_columns:
            where_clauses.append(f"{column} = ?")
            params.append(value)
    
    if not where_clauses:
        return jsonify({'error': 'No valid filters'}), 400
    
    where_sql = " AND ".join(where_clauses)
    params.append(limit)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get filtered data
    query = f"SELECT * FROM telegram_users WHERE {where_sql} LIMIT ?"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    # Get total count
    count_query = f"SELECT COUNT(*) FROM telegram_users WHERE {where_sql}"
    cursor.execute(count_query, params[:-1])  # Exclude limit from count
    total_matches = cursor.fetchone()[0]
    
    conn.close()
    
    data = [dict(row) for row in rows]
    
    return jsonify({
        'matches': total_matches,
        'returned': len(data),
        'data': data
    })

# Route to get statistics about a column
@app.route('/stats/<column>', methods=['GET'])
def get_stats(column):
    """Get statistics for a specific column"""
    valid_columns = ['account_id', 'phone', 'username', 'first_name', 'last_name']
    if column not in valid_columns:
        return jsonify({'error': 'Invalid column name'}), 404
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get unique count
    cursor.execute(f"SELECT COUNT(DISTINCT {column}) FROM telegram_users")
    unique_values = cursor.fetchone()[0]
    
    # Get null count
    cursor.execute(f"SELECT COUNT(*) FROM telegram_users WHERE {column} IS NULL OR {column} = ''")
    null_count = cursor.fetchone()[0]
    
    # Get total count
    cursor.execute("SELECT COUNT(*) FROM telegram_users")
    total_count = cursor.fetchone()[0]
    
    conn.close()
    
    stats = {
        'column': column,
        'total_rows': total_count,
        'unique_values': unique_values,
        'null_count': null_count,
        'fill_rate': round((total_count - null_count) / total_count * 100, 2) if total_count > 0 else 0
    }
    
    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)