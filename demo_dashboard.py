"""Demo script showing all visualizations in a combined dashboard."""
import json
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from azure_sql_agent.visualization_tools import create_visualization_tools


def create_dashboard():
    """Create a combined dashboard with all visualization types."""
    print("🎨 Creating Combined Visualization Dashboard...\n")
    
    # Create tools
    tools = create_visualization_tools()
    create_chart_spec, suggest_viz = tools
    
    # Sample data
    sales_data = [
        {"product": "Widget A", "sales": 1000, "profit": 250},
        {"product": "Widget B", "sales": 1500, "profit": 400},
        {"product": "Widget C", "sales": 800, "profit": 180},
        {"product": "Widget D", "sales": 1200, "profit": 320},
        {"product": "Widget E", "sales": 950, "profit": 210},
    ]
    
    print("📊 Sample Data:")
    for item in sales_data:
        print(f"  {item['product']}: Sales=${item['sales']}, Profit=${item['profit']}")
    
    # Get suggestions
    print("\n💡 Getting visualization suggestions...")
    suggestions = suggest_viz.invoke({
        "query_results": json.dumps(sales_data),
        "columns": "product, sales, profit"
    })
    suggestions_data = json.loads(suggestions)
    print(f"   Found {len(suggestions_data['suggestions'])} suggestions")
    
    # Create subplots: 2 rows, 3 columns
    fig = make_subplots(
        rows=2, cols=3,
        subplot_titles=("Bar Chart: Product Sales", "Line Chart: Sales Trend", 
                       "Pie Chart: Sales Distribution", "Scatter: Sales vs Profit",
                       "Table: Detailed Data", ""),
        specs=[
            [{"type": "bar"}, {"type": "scatter"}, {"type": "pie"}],
            [{"type": "scatter"}, {"type": "table"}, {"type": "scatter"}]
        ],
        vertical_spacing=0.15,
        horizontal_spacing=0.1
    )
    
    # Extract data for plotting
    products = [d["product"] for d in sales_data]
    sales = [d["sales"] for d in sales_data]
    profits = [d["profit"] for d in sales_data]
    
    # 1. Bar Chart (Row 1, Col 1)
    print("\n📊 Adding Bar Chart...")
    fig.add_trace(
        go.Bar(x=products, y=sales, name="Sales", marker_color='lightblue'),
        row=1, col=1
    )
    
    # 2. Line Chart (Row 1, Col 2)
    print("📈 Adding Line Chart...")
    fig.add_trace(
        go.Scatter(x=products, y=sales, mode='lines+markers', name="Sales Trend",
                  line=dict(color='green', width=3), marker=dict(size=10)),
        row=1, col=2
    )
    
    # 3. Pie Chart (Row 1, Col 3)
    print("🥧 Adding Pie Chart...")
    fig.add_trace(
        go.Pie(labels=products, values=sales, name="Sales Distribution"),
        row=1, col=3
    )
    
    # 4. Scatter Plot (Row 2, Col 1)
    print("🔵 Adding Scatter Plot...")
    fig.add_trace(
        go.Scatter(x=sales, y=profits, mode='markers', name="Sales vs Profit",
                  marker=dict(size=15, color=profits, colorscale='Viridis', 
                            showscale=True, colorbar=dict(x=0.45, y=0.25)),
                  text=products, textposition="top center"),
        row=2, col=1
    )
    
    # 5. Table (Row 2, Col 2)
    print("📋 Adding Table...")
    fig.add_trace(
        go.Table(
            header=dict(
                values=["<b>Product</b>", "<b>Sales</b>", "<b>Profit</b>"],
                fill_color='paleturquoise',
                align='left',
                font=dict(size=12, color='black')
            ),
            cells=dict(
                values=[products, sales, profits],
                fill_color='lavender',
                align='left',
                font=dict(size=11)
            )
        ),
        row=2, col=2
    )
    
    # 6. Profit Bar Chart (Row 2, Col 3)
    print("💰 Adding Profit Chart...")
    fig.add_trace(
        go.Bar(x=products, y=profits, name="Profit", marker_color='lightcoral'),
        row=2, col=3
    )
    
    # Update layout
    fig.update_layout(
        title_text="<b>Sales Analytics Dashboard - Combined View</b>",
        title_font_size=24,
        title_x=0.5,
        showlegend=False,
        height=900,
        width=1600,
        paper_bgcolor='rgba(240,240,240,0.9)',
        plot_bgcolor='white'
    )
    
    # Update axes labels
    fig.update_xaxes(title_text="Product", row=1, col=1)
    fig.update_yaxes(title_text="Sales ($)", row=1, col=1)
    
    fig.update_xaxes(title_text="Product", row=1, col=2)
    fig.update_yaxes(title_text="Sales ($)", row=1, col=2)
    
    fig.update_xaxes(title_text="Sales ($)", row=2, col=1)
    fig.update_yaxes(title_text="Profit ($)", row=2, col=1)
    
    fig.update_xaxes(title_text="Product", row=2, col=3)
    fig.update_yaxes(title_text="Profit ($)", row=2, col=3)
    
    print("\n🌐 Opening dashboard in browser...")
    fig.show()
    
    # Also save to HTML file
    output_file = "visualization_dashboard.html"
    fig.write_html(output_file)
    print(f"💾 Dashboard saved to: {output_file}")
    
    print("\n" + "=" * 60)
    print("✅ Combined dashboard created successfully!")
    print("=" * 60)
    print("\nDashboard includes:")
    print("  1. Bar Chart - Product Sales Comparison")
    print("  2. Line Chart - Sales Trend Analysis")
    print("  3. Pie Chart - Sales Distribution")
    print("  4. Scatter Plot - Sales vs Profit Correlation")
    print("  5. Table - Detailed Data View")
    print("  6. Bar Chart - Profit Comparison")
    print("\n✨ All visualizations are interactive - hover, zoom, and pan!")


if __name__ == "__main__":
    try:
        create_dashboard()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
