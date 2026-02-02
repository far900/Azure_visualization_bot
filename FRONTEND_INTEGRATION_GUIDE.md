# Frontend Integration Guide for Angular Developer

## Overview
The SQL Agent API returns **chart specifications** (JSON blueprints) that describe how to render visualizations. Your Angular app needs to parse these specifications and render them using a charting library.

---

## 1. Expected API Response Format

When the agent processes a query that includes visualization, you'll receive a response like:

```json
{
  "answer": "Here are the sales by product...",
  "visualization": {
    "chartType": "bar",
    "title": "Product Sales Comparison",
    "data": [
      {"product": "Widget A", "sales": 1000},
      {"product": "Widget B", "sales": 1500},
      {"product": "Widget C", "sales": 800}
    ],
    "xAxis": "product",
    "yAxis": "sales",
    "layout": {
      "xaxis": {"title": "Product"},
      "yaxis": {"title": "Sales"},
      "barmode": "group"
    }
  }
}
```

---

## 2. Recommended Charting Libraries for Angular

### Option A: **Plotly.js** (Recommended)
- **Why**: Direct compatibility with backend specifications, highly interactive
- **Package**: `plotly.js-angular-component` or `angular-plotly.js`
- **Installation**:
  ```bash
  npm install angular-plotly.js plotly.js-dist-min
  ```

### Option B: **Chart.js with ng2-charts**
- **Why**: Lightweight, simple
- **Package**: `ng2-charts`, `chart.js`
- **Installation**:
  ```bash
  npm install ng2-charts chart.js
  ```

### Option C: **Apache ECharts**
- **Why**: Rich features, good performance
- **Package**: `ngx-echarts`, `echarts`
- **Installation**:
  ```bash
  npm install echarts ngx-echarts
  ```

---

## 3. Chart Types to Support

Your Angular component should handle these chart types:
- `bar` - Bar chart
- `line` - Line chart
- `pie` - Pie chart
- `scatter` - Scatter plot
- `table` - Data table (use Angular Material Table or similar)

---

## 4. Implementation Example (Using Plotly)

### Step 1: Install Dependencies
```bash
npm install angular-plotly.js plotly.js-dist-min
```

### Step 2: Import Module in `app.module.ts`
```typescript
import { PlotlyViaCDNModule } from 'angular-plotly.js';

@NgModule({
  imports: [
    // ... other imports
    PlotlyViaCDNModule
  ]
})
export class AppModule { }
```

### Step 3: Create Visualization Component

**visualization-chart.component.ts**
```typescript
import { Component, Input, OnChanges } from '@angular/core';

export interface ChartSpecification {
  chartType: string;
  title: string;
  data: any[];
  xAxis?: string;
  yAxis?: string;
  layout?: any;
}

@Component({
  selector: 'app-visualization-chart',
  templateUrl: './visualization-chart.component.html',
  styleUrls: ['./visualization-chart.component.css']
})
export class VisualizationChartComponent implements OnChanges {
  @Input() specification!: ChartSpecification;
  
  public graph: any;
  public layout: any;
  public config: any = {
    responsive: true,
    displayModeBar: true,
    displaylogo: false
  };

  ngOnChanges() {
    if (this.specification) {
      this.renderChart();
    }
  }

  private renderChart() {
    const spec = this.specification;
    
    switch (spec.chartType.toLowerCase()) {
      case 'bar':
        this.renderBarChart(spec);
        break;
      case 'line':
        this.renderLineChart(spec);
        break;
      case 'pie':
        this.renderPieChart(spec);
        break;
      case 'scatter':
        this.renderScatterChart(spec);
        break;
      case 'table':
        // Handle table separately (use Angular Material table)
        break;
      default:
        console.warn('Unknown chart type:', spec.chartType);
    }
  }

  private renderBarChart(spec: ChartSpecification) {
    const xValues = spec.data.map(d => d[spec.xAxis!]);
    const yValues = spec.data.map(d => d[spec.yAxis!]);
    
    this.graph = [{
      x: xValues,
      y: yValues,
      type: 'bar',
      marker: { color: '#1f77b4' }
    }];
    
    this.layout = {
      title: spec.title,
      xaxis: { title: spec.xAxis || 'X' },
      yaxis: { title: spec.yAxis || 'Y' },
      ...spec.layout
    };
  }

  private renderLineChart(spec: ChartSpecification) {
    const xValues = spec.data.map(d => d[spec.xAxis!]);
    const yValues = spec.data.map(d => d[spec.yAxis!]);
    
    this.graph = [{
      x: xValues,
      y: yValues,
      type: 'scatter',
      mode: 'lines+markers',
      line: { color: '#2ca02c', width: 2 },
      marker: { size: 8 }
    }];
    
    this.layout = {
      title: spec.title,
      xaxis: { title: spec.xAxis || 'X' },
      yaxis: { title: spec.yAxis || 'Y' },
      ...spec.layout
    };
  }

  private renderPieChart(spec: ChartSpecification) {
    const labels = spec.data.map(d => d[spec.xAxis!]);
    const values = spec.data.map(d => d[spec.yAxis!]);
    
    this.graph = [{
      labels: labels,
      values: values,
      type: 'pie',
      textinfo: 'label+percent',
      hoverinfo: 'label+value+percent'
    }];
    
    this.layout = {
      title: spec.title,
      ...spec.layout
    };
  }

  private renderScatterChart(spec: ChartSpecification) {
    const xValues = spec.data.map(d => d[spec.xAxis!]);
    const yValues = spec.data.map(d => d[spec.yAxis!]);
    
    this.graph = [{
      x: xValues,
      y: yValues,
      type: 'scatter',
      mode: 'markers',
      marker: { size: 12, color: '#ff7f0e' }
    }];
    
    this.layout = {
      title: spec.title,
      xaxis: { title: spec.xAxis || 'X' },
      yaxis: { title: spec.yAxis || 'Y' },
      ...spec.layout
    };
  }
}
```

**visualization-chart.component.html**
```html
<div class="chart-container">
  <plotly-plot 
    *ngIf="specification?.chartType !== 'table'"
    [data]="graph" 
    [layout]="layout"
    [config]="config"
    [useResizeHandler]="true"
    [style]="{'width': '100%', 'height': '500px'}">
  </plotly-plot>
  
  <!-- For table type, use Angular Material table or similar -->
  <app-data-table 
    *ngIf="specification?.chartType === 'table'"
    [data]="specification.data">
  </app-data-table>
</div>
```

**visualization-chart.component.css**
```css
.chart-container {
  width: 100%;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
```

### Step 4: Use in Parent Component

**query-results.component.ts**
```typescript
import { Component } from '@angular/core';
import { SqlAgentService } from './services/sql-agent.service';

@Component({
  selector: 'app-query-results',
  template: `
    <div class="results-container">
      <div class="answer-text">{{ answer }}</div>
      
      <app-visualization-chart 
        *ngIf="chartSpec"
        [specification]="chartSpec">
      </app-visualization-chart>
    </div>
  `
})
export class QueryResultsComponent {
  answer: string = '';
  chartSpec: any = null;

  constructor(private sqlAgentService: SqlAgentService) {}

  executeQuery(query: string) {
    this.sqlAgentService.query(query).subscribe(response => {
      this.answer = response.answer;
      this.chartSpec = response.visualization;
    });
  }
}
```

**sql-agent.service.ts**
```typescript
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class SqlAgentService {
  private apiUrl = 'YOUR_API_ENDPOINT/query';

  constructor(private http: HttpClient) {}

  query(question: string): Observable<any> {
    return this.http.post(this.apiUrl, { question });
  }
}
```

---

## 5. Table Implementation (Angular Material)

For the `table` chart type, use Angular Material:

### Install Angular Material
```bash
ng add @angular/material
```

### Create Data Table Component

**data-table.component.ts**
```typescript
import { Component, Input, OnInit } from '@angular/core';

@Component({
  selector: 'app-data-table',
  template: `
    <div class="table-container">
      <table mat-table [dataSource]="data" class="mat-elevation-z8">
        <ng-container *ngFor="let column of columns" [matColumnDef]="column">
          <th mat-header-cell *matHeaderCellDef>{{ column }}</th>
          <td mat-cell *matCellDef="let element">{{ element[column] }}</td>
        </ng-container>
        
        <tr mat-header-row *matHeaderRowDef="columns"></tr>
        <tr mat-row *matRowDef="let row; columns: columns;"></tr>
      </table>
    </div>
  `,
  styles: [`
    .table-container {
      max-height: 500px;
      overflow: auto;
    }
    table {
      width: 100%;
    }
  `]
})
export class DataTableComponent implements OnInit {
  @Input() data: any[] = [];
  columns: string[] = [];

  ngOnInit() {
    if (this.data && this.data.length > 0) {
      this.columns = Object.keys(this.data[0]);
    }
  }
}
```

---

## 6. Testing Checklist

Ensure the Angular app can handle:
- ✅ Bar charts with multiple data points
- ✅ Line charts for trends
- ✅ Pie charts for distributions
- ✅ Scatter plots for correlations
- ✅ Tables with dynamic columns
- ✅ Empty data gracefully (show message)
- ✅ Error states (invalid specifications)
- ✅ Responsive design (charts resize properly)

---

## 7. Error Handling

```typescript
private renderChart() {
  try {
    if (!this.specification || !this.specification.data) {
      console.warn('No data to visualize');
      return;
    }
    
    if (this.specification.data.length === 0) {
      // Show "No data available" message
      return;
    }
    
    // ... render chart
  } catch (error) {
    console.error('Error rendering chart:', error);
    // Show error message to user
  }
}
```

---

## 8. Example API Responses

### Bar Chart Response
```json
{
  "answer": "Here are the top 5 products by sales",
  "visualization": {
    "chartType": "bar",
    "title": "Top 5 Products by Sales",
    "data": [
      {"product": "Product A", "sales": 15000},
      {"product": "Product B", "sales": 12000}
    ],
    "xAxis": "product",
    "yAxis": "sales"
  }
}
```

### Table Response
```json
{
  "answer": "Here is the customer list",
  "visualization": {
    "chartType": "table",
    "title": "Customer List",
    "data": [
      {"name": "John Doe", "email": "john@example.com", "sales": 5000},
      {"name": "Jane Smith", "email": "jane@example.com", "sales": 7500}
    ]
  }
}
```

---

## 9. Summary for Developer

**What you need to do:**
1. Install `angular-plotly.js` and `plotly.js-dist-min`
2. Create a reusable `VisualizationChartComponent` that accepts chart specifications
3. Parse the `chartType` field and render accordingly
4. Handle `table` type separately with Angular Material Table
5. Add error handling for invalid/empty data
6. Make charts responsive

**Key Points:**
- The backend provides **specifications**, not rendered charts
- You control the visual styling and interactivity
- All chart types follow the same input format
- Charts should be interactive (hover, zoom, pan)

---

## Need Help?
Contact the backend team if:
- Specification format is unclear
- New chart types are needed
- Data format doesn't match expectations
