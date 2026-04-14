"""Flask entry point for the Code Complexity Analyzer web app."""

from flask import Flask, render_template, request, jsonify

from analyzer import CodeAnalyzer
from exceptions import AnalyzerError, EmptyInputError
from github_fetcher import fetch_github_python_file
from visualizer import generate_complexity_bar, generate_metrics_heatmap

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    source_type = data.get('type')
    content = data.get('content')

    if not source_type or not content:
        return jsonify({"error": "Missing type or content"}), 400

    try:
        source_name = ""
        source = ""

        if source_type == 'paste':
            source = content
            source_name = data.get('filename') or 'pasted_input.py'
        elif source_type == 'github':
            source = fetch_github_python_file(content)
            source_name = content
        else:
            return jsonify({"error": "Invalid source type"}), 400

        if not source.strip():
            raise EmptyInputError("No input code provided")

        analyzer = CodeAnalyzer(source_code=source, source_name=source_name)
        result = analyzer.analyze()

        functions = result.get("functions", [])
        
        complexity_chart = generate_complexity_bar(functions)
        heatmap_chart = generate_metrics_heatmap(functions)

        result['charts'] = {
            'complexity_bar': complexity_chart,
            'metrics_heatmap': heatmap_chart
        }

        return jsonify(result)

    except AnalyzerError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Unexpected error: {str(exc)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
