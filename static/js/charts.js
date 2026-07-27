/* ==========================================================================
   FINVERSE 3D - CHART.JS ENGINE
   ========================================================================== */

let activeCategoryChart = null;
let activeTrendChart = null;
let activeBudgetChart = null;

function formatINR(value) {
  return '₹' + Number(value).toLocaleString('en-IN', {
    maximumFractionDigits: 2,
    minimumFractionDigits: 2
  });
}

/* 1. Expense Category Doughnut Chart */
function renderCategoryExpenseChart(canvasId, categoryData) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  if (activeCategoryChart) {
    activeCategoryChart.destroy();
  }

  const labels = Object.keys(categoryData);
  const data = Object.values(categoryData);

  if (labels.length === 0 || data.every(val => val === 0)) {
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.font = '14px Inter, sans-serif';
    ctx.fillStyle = '#9da9c7';
    ctx.textAlign = 'center';
    ctx.fillText('No expense data logged for this period.', canvas.width / 2, canvas.height / 2);
    return;
  }

  const colors = [
    '#8b5cf6', '#3b82f6', '#22d3ee', '#10b981',
    '#ef4444', '#f59e0b', '#ec4899', '#6366f1', '#14b8a6'
  ];

  activeCategoryChart = new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: colors.slice(0, labels.length),
        borderWidth: 2,
        borderColor: '#0d1326'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: { color: '#f6f8ff', font: { family: 'Inter' } }
        },
        tooltip: {
          callbacks: {
            label: function (context) {
              return ` ${context.label}: ${formatINR(context.raw)}`;
            }
          }
        }
      },
      cutout: '70%'
    }
  });
}

/* 2. Six-Month Trend Line Chart */
function renderMonthlyTrendChart(canvasId, trendList) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  if (activeTrendChart) {
    activeTrendChart.destroy();
  }

  const labels = trendList.map(item => item.month_label);
  const incomeData = trendList.map(item => item.income);
  const expenseData = trendList.map(item => item.expense);

  activeTrendChart = new Chart(canvas, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Income',
          data: incomeData,
          borderColor: '#10b981',
          backgroundColor: 'rgba(16, 185, 129, 0.15)',
          fill: true,
          tension: 0.35,
          pointRadius: 4,
          pointHoverRadius: 6
        },
        {
          label: 'Expenses',
          data: expenseData,
          borderColor: '#ef4444',
          backgroundColor: 'rgba(239, 68, 68, 0.15)',
          fill: true,
          tension: 0.35,
          pointRadius: 4,
          pointHoverRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          grid: { color: 'rgba(255, 255, 255, 0.08)' },
          ticks: { color: '#9da9c7' }
        },
        y: {
          grid: { color: 'rgba(255, 255, 255, 0.08)' },
          ticks: {
            color: '#9da9c7',
            callback: function (val) { return '₹' + val; }
          }
        }
      },
      plugins: {
        legend: {
          position: 'top',
          labels: { color: '#f6f8ff' }
        },
        tooltip: {
          callbacks: {
            label: function (context) {
              return ` ${context.dataset.label}: ${formatINR(context.raw)}`;
            }
          }
        }
      }
    }
  });
}

/* 3. Budget vs Actual Bar Chart */
function renderBudgetVsSpendingChart(canvasId, budgetList) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  if (activeBudgetChart) {
    activeBudgetChart.destroy();
  }

  const labels = budgetList.map(b => b.category);
  const budgetData = budgetList.map(b => b.amount);
  const spentData = budgetList.map(b => b.spent);

  activeBudgetChart = new Chart(canvas, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Budget Limit',
          data: budgetData,
          backgroundColor: 'rgba(59, 130, 246, 0.6)',
          borderRadius: 4
        },
        {
          label: 'Actual Spent',
          data: spentData,
          backgroundColor: 'rgba(239, 68, 68, 0.8)',
          borderRadius: 4
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          grid: { color: 'rgba(255, 255, 255, 0.08)' },
          ticks: { color: '#9da9c7' }
        },
        y: {
          grid: { color: 'rgba(255, 255, 255, 0.08)' },
          ticks: {
            color: '#9da9c7',
            callback: function (val) { return '₹' + val; }
          }
        }
      },
      plugins: {
        legend: {
          labels: { color: '#f6f8ff' }
        },
        tooltip: {
          callbacks: {
            label: function (context) {
              return ` ${context.dataset.label}: ${formatINR(context.raw)}`;
            }
          }
        }
      }
    }
  });
}
