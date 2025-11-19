import sys
from io import StringIO, BytesIO
import traceback
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import base64
from flask import Flask, render_template, request, jsonify
import sqlite3
import ast  # KOTTA (NEW): Add this import for kernel logic

# Optional ML Imports (not mandatory now)
try:
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.metrics import accuracy_score, mean_squared_error, r2_score
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    import statsmodels.api as sm
except:
    pass


app = Flask(__name__)


# =====================================================================
# IMAGE → Base64
# =====================================================================
def fig_to_base64_png(fig):
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    plt.close(fig) # MARPU: Close the figure after saving
    return img_b64

# =====================================================================
# ✅ SQL Persistent DB
# =====================================================================
def create_sql_connection():
    conn = sqlite3.connect("dspython.db")
    cursor = conn.cursor()

    # ---------------- Employees ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Employees (
        EmployeeID INTEGER PRIMARY KEY,
        FirstName TEXT,
        LastName TEXT,
        Department TEXT,
        Salary REAL
    );
    """)

    cursor.execute("SELECT COUNT(*) FROM Employees;")
    if cursor.fetchone()[0] == 0:
        employees_data = [
            (101, 'Ravi', 'Kumar', 'IT', 60000),
            (102, 'Priya', 'Reddy', 'HR', 55000),
            (103, 'Suresh', 'Babu', 'Finance', 75000),
            (104, 'Anjali', 'Devi', 'IT', 62000),
            (105, 'Deepak', 'Vema', 'HR', 58000)
        ]
        cursor.executemany(
            "INSERT INTO Employees VALUES (?, ?, ?, ?, ?)",
            employees_data
        )

    # ---------------- Projects ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Projects (
        ProjectID INTEGER PRIMARY KEY,
        ProjectName TEXT,
        Department TEXT,
        Budget REAL
    );
    """)

    cursor.execute("SELECT COUNT(*) FROM Projects;")
    if cursor.fetchone()[0] == 0:
        projects_data = [
            (1, 'E-commerce Redesign', 'IT', 50000),
            (2, 'Annual Appraisal', 'HR', 10000),
            (3, 'Q3 Financial Audit', 'Finance', 25000),
            (4, 'Server Migration', 'IT', 80000)
        ]
        cursor.executemany(
            "INSERT INTO Projects VALUES (?, ?, ?, ?)",
            projects_data
        )

    conn.commit()
    return conn, cursor


# =====================================================================
# ✅ Execute SQL Query
# =====================================================================
def execute_sql_query(user_code):
    output = {"stdout": "", "stderr": "", "columns": [], "rows": []}
    conn = None

    try:
        conn, cursor = create_sql_connection()
        
        # We need to handle multiple statements or just one
        # Try to execute as script first (for INSERT/UPDATE/CREATE)
        cursor.executescript(user_code)
        
        # If it was a SELECT, run the last statement again to fetch results
        statements = [s.strip() for s in user_code.split(';') if s.strip()]
        if statements and statements[-1].upper().startswith('SELECT'):
            cursor.execute(statements[-1])
            if cursor.description:
                output["columns"] = [c[0] for c in cursor.description]
                output["rows"] = cursor.fetchall()
            output["stdout"] = "Query successful."
        else:
             output["stdout"] = "Query executed successfully."

        conn.commit()

    except sqlite3.Error as e:
        output["stderr"] = f"SQL Error: {e}"
        if conn:
            conn.rollback() # Rollback changes on error
    except Exception as e:
        output["stderr"] = f"Execution Error: {e}"
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

    return output


# =====================================================================
# ROUTES
# =====================================================================

# ... [ ALL YOUR OTHER ROUTES ARE UNCHANGED ] ...
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


# ---------------- PYTHON BASIC ----------------
@app.route('/variables')
def variables():
    return render_template('variables.html')

@app.route('/conditional_statements')
def conditional_statements():
    return render_template('conditional_statements.html')

@app.route('/functions')
def functions():
    return render_template('functions.html')

@app.route('/for_loop')
def for_loop():
    return render_template('for_loop.html')

@app.route('/while_loop')
def while_loop():
    return render_template('while_loop.html')

@app.route('/control_statements')
def control_statements():
    return render_template('control_statements.html')

@app.route('/exception_handling')
def exception_handling():
    return render_template('exception_handling.html')


# ---------------- ADV PYTHON ----------------
@app.route('/data_structures')
def data_structures():
    return render_template('data_structures.html')

@app.route('/file_handling')
def file_handling():
    return render_template('file_handling.html')

@app.route('/oop')
def oop():
    return render_template('oop.html')

@app.route('/modules_and_packages')
def modules_and_packages():
    return render_template('modules_and_packages.html')


# =====================================================================
# ✅ DATA CLEANING
# =====================================================================
@app.route('/data_cleaning_intro')
def data_cleaning_intro():
    return render_template('data_cleaning_intro.html')

@app.route('/get_started_with_pandas_and_numpy')
def get_started_with_pandas_and_numpy():
    return render_template('get_started_with_pandas_and_numpy.html')

@app.route('/handling_missing_values')
def handling_missing_values():
    return render_template('handling_missing_values.html')

@app.route('/handling_duplicates_and_inconsistency')
def handling_duplicates_and_inconsistency():
    return render_template('handling_duplicates_and_inconsistency.html')

@app.route('/datatype_conversion')
def datatype_conversion():
    return render_template('datatype_conversion.html')

@app.route('/handling_outliers')
def handling_outliers():
    return render_template('handling_outliers.html')

@app.route('/data_transformation')
def data_transformation():
    return render_template('data_transformation.html')

@app.route('/merging_and_joining_dataframes')
def merging_and_joining_dataframes():
    return render_template('merging_and_joining_dataframes.html')


# =====================================================================
# ✅ EDA (Visualization)
# =====================================================================
@app.route('/eda_intro')
def eda_intro():
    return render_template('eda_intro.html')

@app.route('/eda_univariate_analysis')
def eda_univariate_analysis():
    return render_template('eda_univariate_analysis.html')

@app.route('/eda_bivariate_numeric')
def eda_bivariate_numeric():
    return render_template('eda_bivariate_numeric.html')

@app.route('/eda_bivariate_categorical')
def eda_bivariate_categorical():
    return render_template('eda_bivariate_categorical.html')

@app.route('/eda_multivariate_analysis')
def eda_multivariate_analysis():
    return render_template('eda_multivariate_analysis.html')


# =====================================================================
# ✅ SQL PAGES
# =====================================================================
@app.route('/sql_intro')
def sql_intro():
    return render_template('sql_intro.html')

@app.route('/sql_basic_queries')
def sql_basic_queries():
    return render_template('sql_basic_queries.html')

@app.route('/sql_aggregate_functions')
def sql_aggregate_functions():
    return render_template('sql_aggregate_functions.html')

@app.route('/sql_joins')
def sql_joins():
    return render_template('sql_joins.html')

@app.route('/sql_data_manipulation')
def sql_data_manipulation():
    return render_template('sql_data_manipulation.html')

@app.route('/sql_subqueries')
def sql_subqueries():
    return render_template('sql_subqueries.html')

@app.route('/sql_window_functions')
def sql_window_functions():
    return render_template('sql_window_functions.html')

# =====================================================================
# ✅ Supervised ML
# =====================================================================
# === ML TOPICS (20) ===
@app.route('/ml_supervised_intro')
def ml_supervised_intro():
    return render_template('ml_supervised_intro.html')

@app.route('/ml_linear_regression')
def ml_linear_regression():
    return render_template('ml_linear_regression.html')

@app.route('/ml_logistic_regression')
def ml_logistic_regression():
    return render_template('ml_logistic_regression.html')

@app.route('/ml_decision_tree')
def ml_decision_tree():
    return render_template('ml_decision_tree.html')

@app.route('/ml_random_forest')
def ml_random_forest():
    return render_template('ml_random_forest.html')

@app.route('/ml_svm')
def ml_svm():
    return render_template('ml_svm.html')

@app.route('/ml_knn')
def ml_knn():
    return render_template('ml_knn.html')

@app.route('/ml_naive_bayes')
def ml_naive_bayes():
    return render_template('ml_naive_bayes.html')

@app.route('/ml_model_evaluation')
def ml_model_evaluation():
    return render_template('ml_model_evaluation.html')

@app.route('/ml_clustering')
def ml_clustering():
    return render_template('ml_clustering.html')

@app.route('/ml_dimensionality_reduction')
def ml_dimensionality_reduction():
    return render_template('ml_dimensionality_reduction.html')

@app.route('/ml_neural_networks')
def ml_neural_networks():
    return render_template('ml_neural_networks.html')

@app.route('/ml_ensemble_methods')
def ml_ensemble_methods():
    return render_template('ml_ensemble_methods.html')

@app.route('/ml_feature_engineering')
def ml_feature_engineering():
    return render_template('ml_feature_engineering.html')

@app.route('/ml_anomaly_detection')
def ml_anomaly_detection():
    return render_template('ml_anomaly_detection.html')

@app.route('/ml_time_series')
def ml_time_series():
    return render_template('ml_time_series.html')

@app.route('/ml_recommendation_systems')
def ml_recommendation_systems():
    return render_template('ml_recommendation_systems.html')

@app.route('/ml_nlp_basics')
def ml_nlp_basics():
    return render_template('ml_nlp_basics.html')

@app.route('/ml_deep_learning')
def ml_deep_learning():
    return render_template('ml_deep_learning.html')

@app.route('/ml_deployment')
def ml_deployment():
    return render_template('ml_deployment.html')


# =====================================================================
# ✅ Execute SQL Query
# =====================================================================

@app.route('/dl_intro')
def dl_intro():
    return render_template('dl_intro.html')

# =====================================================================
# ✅ Challenges
# =====================================================================
# === ML TOPICS (20) ===
@app.route('/challenge_pro')
def challenge_pro():
    return render_template('challenge_pro.html')

@app.route('/challenge_epic')
def challenge_epic():
    return render_template('challenge_epic.html')

@app.route('/challenge_legendary')
def challenge_legendary():
    return render_template('challenge_legendary.html')
# =====================================================================
# ✅ KOTTA (NEW): Execute Python (with Kernel Magic)
# =====================================================================
@app.route('/run', methods=['POST'])
def run_code():
    user_code = request.json.get('code', '').strip()
    language = request.json.get('language', 'python')

    # ---------- SQL ----------
    if language == 'sql':
        return jsonify(execute_sql_query(user_code))

    # ---------- Python ----------
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout = txt_buf = StringIO()
    sys.stderr = err_buf = StringIO()
    
    output = {"stdout": "", "stderr": "", "images": []} 
    
    execution_globals = {
        "pd": pd, "np": np, "plt": plt,
        "fig_to_base64_png": fig_to_base64_png
    }
    
    try:
        import seaborn as sns
        execution_globals["sns"] = sns
    except ImportError:
        pass

    if 'sklearn' in sys.modules:
        execution_globals.update({
            "train_test_split": train_test_split,
            "StandardScaler": StandardScaler, "MinMaxScaler": MinMaxScaler, "OneHotEncoder": OneHotEncoder,
            "LinearRegression": LinearRegression, "LogisticRegression": LogisticRegression,
            "RandomForestClassifier": RandomForestClassifier, "RandomForestRegressor": RandomForestRegressor,
            "accuracy_score": accuracy_score, "mean_squared_error": mean_squared_error, "r2_score": r2_score,
            "KMeans": KMeans,
            "PCA": PCA,
            "sm": sm
        })

    try:
        # KOTTA (NEW): This is the "Kernel Magic"
        # 1. Parse the code
        tree = ast.parse(user_code)
        
        # 2. Check if the last line is an "expression" (like `df` or `z_scores.head()`)
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            # 3. If it is, execute all code *before* the last line
            main_body = ast.Module(tree.body[:-1], [])
            exec(compile(main_body, "<string>", "exec"), execution_globals)
            
            # 4. Then, "evaluate" the last line and get its result
            last_expression = ast.Expression(tree.body[-1].value)
            last_result = eval(compile(last_expression, "<string>", "eval"), execution_globals)
            
            # 5. If the result is something, print it (as HTML for DataFrames)
            if last_result is not None:
                if isinstance(last_result, pd.DataFrame):
                    # Print as HTML with a custom class and no border
                    print(last_result.to_html(classes='df_style', border=0, justify='left'))
                else:
                    print(last_result)
        else:
            # 6. If the last line is not an expression (e.g., a 'for' loop or assignment), just run all the code
            exec(user_code, execution_globals) 
            
    except Exception:
        traceback.print_exc(file=err_buf)

    sys.stdout, sys.stderr = old_out, old_err
    
    # KOTTA (NEW): Capture any Matplotlib plots
    images_b64 = []
    for fig_num in plt.get_fignums():
        fig = plt.figure(fig_num)
        images_b64.append(fig_to_base64_png(fig))
    
    output["images"] = images_b64
    output["stdout"] = txt_buf.getvalue()
    output["stderr"] = err_buf.getvalue()

    return jsonify(output)


# =====================================================================
# MAIN
# =====================================================================
if __name__ == "__main__":
    app.run(debug=True)