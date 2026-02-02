"""Unit tests for the visualization agent."""
import json
import pytest
from azure_sql_agent.visualization_tools import create_visualization_tools


class TestVisualizationTools:
    """Test suite for visualization tools."""
    
    @pytest.fixture
    def viz_tools(self):
        """Create visualization tools for testing."""
        return create_visualization_tools()
    
    @pytest.fixture
    def sample_data(self):
        """Sample data for testing."""
        return [
            {"product": "Widget A", "sales": 1000},
            {"product": "Widget B", "sales": 1500},
            {"product": "Widget C", "sales": 800},
        ]
    
    def test_create_chart_specification_bar_chart(self, viz_tools, sample_data):
        """Test creating a bar chart specification."""
        create_chart_spec = viz_tools[0]
        
        result = create_chart_spec.invoke({
            "data": json.dumps(sample_data),
            "chart_type": "bar",
            "title": "Product Sales",
            "x_axis": "product",
            "y_axis": "sales"
        })
        
        spec = json.loads(result)
        
        assert spec["chartType"] == "bar"
        assert spec["title"] == "Product Sales"
        assert spec["xAxis"] == "product"
        assert spec["yAxis"] == "sales"
        assert len(spec["data"]) == 3
        assert "layout" in spec
        assert spec["layout"]["barmode"] == "group"
    
    def test_create_chart_specification_line_chart(self, viz_tools, sample_data):
        """Test creating a line chart specification."""
        create_chart_spec = viz_tools[0]
        
        result = create_chart_spec.invoke({
            "data": json.dumps(sample_data),
            "chart_type": "line",
            "title": "Sales Trend",
            "x_axis": "product",
            "y_axis": "sales"
        })
        
        spec = json.loads(result)
        
        assert spec["chartType"] == "line"
        assert spec["title"] == "Sales Trend"
        assert "layout" in spec
    
    def test_create_chart_specification_pie_chart(self, viz_tools, sample_data):
        """Test creating a pie chart specification."""
        create_chart_spec = viz_tools[0]
        
        result = create_chart_spec.invoke({
            "data": json.dumps(sample_data),
            "chart_type": "pie",
            "title": "Sales Distribution",
            "x_axis": "product",
            "y_axis": "sales"
        })
        
        spec = json.loads(result)
        
        assert spec["chartType"] == "pie"
        assert spec["title"] == "Sales Distribution"
        assert "layout" in spec
        assert "labels" in spec["layout"]
        assert "values" in spec["layout"]
    
    def test_create_chart_specification_scatter_chart(self, viz_tools, sample_data):
        """Test creating a scatter chart specification."""
        create_chart_spec = viz_tools[0]
        
        result = create_chart_spec.invoke({
            "data": json.dumps(sample_data),
            "chart_type": "scatter",
            "title": "Sales Analysis",
            "x_axis": "product",
            "y_axis": "sales"
        })
        
        spec = json.loads(result)
        
        assert spec["chartType"] == "scatter"
        assert "layout" in spec
        assert spec["layout"]["mode"] == "markers"
    
    def test_create_chart_specification_table(self, viz_tools, sample_data):
        """Test creating a table specification."""
        create_chart_spec = viz_tools[0]
        
        result = create_chart_spec.invoke({
            "data": json.dumps(sample_data),
            "chart_type": "table",
            "title": "Sales Data"
        })
        
        spec = json.loads(result)
        
        assert spec["chartType"] == "table"
        assert "layout" in spec
        assert "columns" in spec["layout"]
        assert set(spec["layout"]["columns"]) == {"product", "sales"}
    
    def test_suggest_visualization_two_columns(self, viz_tools, sample_data):
        """Test visualization suggestions for two-column data."""
        suggest_viz = viz_tools[1]
        
        result = suggest_viz.invoke({
            "query_results": json.dumps(sample_data),
            "columns": "product, sales"
        })
        
        suggestions = json.loads(result)
        
        assert "suggestions" in suggestions
        assert "rowCount" in suggestions
        assert suggestions["rowCount"] == 3
        
        # Should suggest bar, line, pie (small dataset), and table
        types = [s["type"] for s in suggestions["suggestions"]]
        assert "bar" in types
        assert "line" in types
        assert "pie" in types  # Small dataset (3 rows <= 10)
        assert "table" in types
    
    def test_suggest_visualization_many_columns(self, viz_tools):
        """Test visualization suggestions for multi-column data."""
        suggest_viz = viz_tools[1]
        
        data = [
            {"col1": 1, "col2": 2, "col3": 3, "col4": 4},
            {"col1": 5, "col2": 6, "col3": 7, "col4": 8},
        ]
        
        result = suggest_viz.invoke({
            "query_results": json.dumps(data),
            "columns": "col1, col2, col3, col4"
        })
        
        suggestions = json.loads(result)
        
        assert "suggestions" in suggestions
        types = [s["type"] for s in suggestions["suggestions"]]
        assert "scatter" in types  # Should suggest scatter for 3+ columns
        assert "table" in types
    
    def test_suggest_visualization_empty_data(self, viz_tools):
        """Test visualization suggestions for empty data."""
        suggest_viz = viz_tools[1]
        
        result = suggest_viz.invoke({
            "query_results": json.dumps([]),
            "columns": "col1, col2"
        })
        
        suggestions = json.loads(result)
        
        assert "suggestions" in suggestions
        assert suggestions["suggestions"] == ["No data to visualize"]
    
    def test_create_chart_with_invalid_json(self, viz_tools):
        """Test error handling for invalid JSON data."""
        create_chart_spec = viz_tools[0]
        
        result = create_chart_spec.invoke({
            "data": "invalid json",
            "chart_type": "bar",
            "title": "Test"
        })
        
        spec = json.loads(result)
        assert "error" in spec
    
    def test_suggest_visualization_with_large_dataset(self, viz_tools):
        """Test that pie chart is not suggested for large datasets."""
        suggest_viz = viz_tools[1]
        
        # Create data with more than 10 rows
        data = [{"category": f"Cat{i}", "value": i*10} for i in range(15)]
        
        result = suggest_viz.invoke({
            "query_results": json.dumps(data),
            "columns": "category, value"
        })
        
        suggestions = json.loads(result)
        types = [s["type"] for s in suggestions["suggestions"]]
        
        # Should not suggest pie for large dataset (15 rows > 10)
        assert "pie" not in types
        assert "bar" in types
        assert "line" in types


def test_tools_are_langchain_tools():
    """Verify that the tools are properly decorated as LangChain tools."""
    tools = create_visualization_tools()
    
    assert len(tools) == 2
    
    # Check that tools have required attributes
    for tool in tools:
        assert hasattr(tool, 'name')
        assert hasattr(tool, 'description')
        assert hasattr(tool, 'invoke')
    
    # Check tool names
    tool_names = [tool.name for tool in tools]
    assert "create_chart_specification" in tool_names
    assert "suggest_visualization" in tool_names


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
