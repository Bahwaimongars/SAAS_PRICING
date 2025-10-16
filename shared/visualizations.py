# shared/visualizations.py

import json
from typing import Dict, List, Optional


def generate_plotly_bar_chart(data: Dict, title: str, x_label: str, y_label: str) -> str:
    """Generate Plotly bar chart configuration"""
    config = {
        "type": "bar",
        "data": [{
            "x": list(data.keys()),
            "y": list(data.values()),
            "type": "bar",
            "marker": {
                "color": "#3b82f6"
            }
        }],
        "layout": {
            "title": title,
            "xaxis": {"title": x_label},
            "yaxis": {"title": y_label},
            "hovermode": "closest"
        }
    }
    return json.dumps(config)


def generate_plotly_line_chart(x_data: List, y_data: List, title: str, x_label: str, y_label: str) -> str:
    """Generate Plotly line chart configuration"""
    config = {
        "type": "scatter",
        "data": [{
            "x": x_data,
            "y": y_data,
            "type": "scatter",
            "mode": "lines+markers",
            "line": {"color": "#10b981", "width": 3},
            "marker": {"size": 8}
        }],
        "layout": {
            "title": title,
            "xaxis": {"title": x_label},
            "yaxis": {"title": y_label},
            "hovermode": "closest"
        }
    }
    return json.dumps(config)


def generate_plotly_pie_chart(data: Dict, title: str) -> str:
    """Generate Plotly pie chart configuration"""
    config = {
        "type": "pie",
        "data": [{
            "labels": list(data.keys()),
            "values": list(data.values()),
            "type": "pie",
            "hole": 0.4,
            "marker": {
                "colors": ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]
            }
        }],
        "layout": {
            "title": title
        }
    }
    return json.dumps(config)


def generate_plotly_grouped_bar(categories: List[str], datasets: List[Dict], title: str) -> str:
    """Generate grouped bar chart for scenario comparison"""
    traces = []
    colors = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444"]

    for idx, dataset in enumerate(datasets):
        traces.append({
            "x": categories,
            "y": dataset["values"],
            "name": dataset["name"],
            "type": "bar",
            "marker": {"color": colors[idx % len(colors)]}
        })

    config = {
        "data": traces,
        "layout": {
            "title": title,
            "barmode": "group",
            "hovermode": "closest"
        }
    }
    return json.dumps(config)


def generate_pricing_table_html(plans: List[Dict], most_popular_index: int = 1) -> str:
    """Generate HTML for pricing table"""
    html_parts = ['<div class="pricing-grid">']

    for idx, plan in enumerate(plans):
        is_popular = idx == most_popular_index
        card_class = "pricing-card featured" if is_popular else "pricing-card"

        html_parts.append(f'<div class="{card_class}">')

        if is_popular:
            html_parts.append('<span class="badge">Most Popular</span>')

        html_parts.append(f'<h3>{plan.get("name", "")}</h3>')

        price = plan.get("price_monthly", "")
        if isinstance(price, (int, float)):
            html_parts.append(f'<p class="price">{price}€<span>/mois</span></p>')
        else:
            html_parts.append(f'<p class="price">{price}</p>')

        yearly_price = plan.get("price_yearly", "")
        if yearly_price and isinstance(yearly_price, (int, float)):
            html_parts.append(f'<p class="yearly">{yearly_price}€/an</p>')

        features = plan.get("features_included", [])
        if features:
            html_parts.append('<ul class="features">')
            for feature in features:
                html_parts.append(f'<li>✓ {feature}</li>')
            html_parts.append('</ul>')

        margin = plan.get("margin")
        if margin:
            html_parts.append('<div class="metrics">')
            html_parts.append(f'<p>Marge: {int(margin * 100)}%</p>')
            html_parts.append(f'<p>Cible: {plan.get("target_segment", "")}</p>')
            html_parts.append('</div>')

        html_parts.append('</div>')

    html_parts.append('</div>')
    return '\n'.join(html_parts)


def generate_metric_card_html(title: str, value: str, icon: str = "📊") -> str:
    """Generate HTML for metric card"""
    return f'''
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <h3>{title}</h3>
        <p class="metric-value">{value}</p>
    </div>
    '''


def generate_timeline_html(phases: List[Dict]) -> str:
    """Generate HTML for timeline/roadmap"""
    html_parts = ['<div class="timeline">']

    for phase in phases:
        html_parts.append('<div class="timeline-item">')
        html_parts.append(f'<h3>{phase.get("title", "")}</h3>')
        html_parts.append(f'<p class="duration">{phase.get("duration", "")}</p>')

        tasks = phase.get("tasks", [])
        if tasks:
            html_parts.append('<ul class="task-list">')
            for task in tasks:
                html_parts.append(f'<li>☐ {task}</li>')
            html_parts.append('</ul>')

        html_parts.append('</div>')

    html_parts.append('</div>')
    return '\n'.join(html_parts)


def format_currency(amount: float, currency: str = "EUR") -> str:
    """Format amount as currency"""
    symbol = "€" if currency == "EUR" else "$"
    if amount >= 1000:
        return f"{amount:,.0f}{symbol}"
    else:
        return f"{amount:.2f}{symbol}"


def format_percentage(value: float) -> str:
    """Format value as percentage"""
    return f"{value:.1f}%"


def create_chart_js_config(chart_type: str, labels: List, data: List, title: str) -> Dict:
    """Create Chart.js configuration"""
    return {
        "type": chart_type,
        "data": {
            "labels": labels,
            "datasets": [{
                "label": title,
                "data": data,
                "backgroundColor": [
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(16, 185, 129, 0.8)',
                    'rgba(245, 158, 11, 0.8)',
                    'rgba(239, 68, 68, 0.8)',
                    'rgba(139, 92, 246, 0.8)'
                ],
                "borderColor": [
                    'rgba(59, 130, 246, 1)',
                    'rgba(16, 185, 129, 1)',
                    'rgba(245, 158, 11, 1)',
                    'rgba(239, 68, 68, 1)',
                    'rgba(139, 92, 246, 1)'
                ],
                "borderWidth": 2
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "title": {
                    "display": True,
                    "text": title
                },
                "legend": {
                    "display": True
                }
            }
        }
    }
