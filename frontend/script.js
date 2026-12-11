"use strict";

const chartRegistry = new Map();
const palette = ["#2878b5", "#42a89c", "#e39b4a", "#7c6bb1", "#d06b62"];
let requestSequence = 0;

const formatNumber = (value, digits = 0) => {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "—";
  }
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value);
};

const formatUnits = (value, digits = 2) => {
  if (value === null || value === undefined) {
    return "—";
  }
  return `${formatNumber(value, digits)} units`;
};

const chartOptions = (xTitle, yTitle, extra = {}) => {
  const base = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { intersect: false, mode: "index" },
    plugins: {
      legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8 } },
      tooltip: { enabled: true },
    },
    scales: {
      x: {
        title: { display: true, text: xTitle, color: "#718096" },
        grid: { display: false },
        ticks: { color: "#718096", maxRotation: 0, autoSkip: true },
      },
      y: {
        title: { display: true, text: yTitle, color: "#718096" },
        beginAtZero: true,
        grid: { color: "#edf1f5" },
        ticks: { color: "#718096" },
      },
    },
  };
  const extraScales = extra.scales || {};
  return {
    ...base,
    ...extra,
    scales: {
      ...base.scales,
      ...extraScales,
      x: { ...base.scales.x, ...(extraScales.x || {}) },
      y: { ...base.scales.y, ...(extraScales.y || {}) },
    },
  };
};

const renderChart = (canvasId, type, data, options) => {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const existing = chartRegistry.get(canvasId);
  if (existing) existing.destroy();
  const chart = new Chart(canvas, { type, data, options });
  chartRegistry.set(canvasId, chart);
};

const setSelectOptions = (select, values, allLabel) => {
  const currentValue = select.value;
  select.replaceChildren(new Option(allLabel, ""));
  values.forEach((value) => select.add(new Option(value, value)));
  select.value = values.includes(currentValue) ? currentValue : "";
};

const renderDashboard = (payload) => {
  const { kpis, options } = payload;
  document.getElementById("kpiRevenue").textContent = formatUnits(kpis.total_revenue);
  document.getElementById("kpiOrders").textContent = formatNumber(kpis.total_orders);
  document.getElementById("kpiCustomers").textContent = formatNumber(kpis.total_customers);
  document.getElementById("kpiAov").textContent = formatUnits(kpis.average_order_value);
  document.getElementById("kpiRating").textContent =
    kpis.average_customer_rating === null
      ? "—"
      : `${formatNumber(kpis.average_customer_rating, 2)} / 5`;

  const startDate = document.getElementById("startDate");
  const endDate = document.getElementById("endDate");
  if (!startDate.value) startDate.value = options.start_date;
  if (!endDate.value) endDate.value = options.end_date;
  startDate.min = options.start_date;
  startDate.max = options.end_date;
  endDate.min = options.start_date;
  endDate.max = options.end_date;
  setSelectOptions(document.getElementById("regionFilter"), options.regions, "All regions");
  setSelectOptions(
    document.getElementById("categoryFilter"),
    options.categories,
    "All categories",
  );
  document.getElementById("lastUpdated").textContent =
    `${formatNumber(kpis.filtered_records)} filtered records`;

  const notice = document.getElementById("futureDateNotice");
  if (kpis.future_dated_orders > 0) {
    notice.hidden = false;
    notice.textContent =
      `${formatNumber(kpis.future_dated_orders)} of ${formatNumber(kpis.filtered_records)} ` +
      "filtered records are future-dated relative to the project cutoff. They remain included " +
      "in totals and are separated in the time-series chart.";
  } else {
    notice.hidden = true;
  }

  const repeatSummary = payload.customer_analysis;
  document.getElementById("repeatCustomerSummary").textContent =
    `${formatNumber(repeatSummary.repeat_customers)} repeat customer IDs ` +
    `(${formatNumber(repeatSummary.repeat_customer_share, 1)}%)`;
  const correlation = payload.delivery_analysis.delivery_rating_correlation;
  document.getElementById("deliveryCorrelation").textContent =
    correlation === null
      ? "Not enough data for a correlation"
      : `Delivery/rating Pearson r: ${formatNumber(correlation, 3)}`;

  const monthly = payload.sales_over_time;
  renderChart(
    "salesTrendChart",
    "line",
    {
      labels: monthly.map((item) => item.month),
      datasets: [
        {
          label: "Rows dated on/before cutoff",
          data: monthly.map((item) => item.observed_revenue),
          borderColor: palette[0],
          backgroundColor: `${palette[0]}22`,
          pointRadius: 1,
          borderWidth: 2,
          spanGaps: false,
          tension: 0.18,
        },
        {
          label: "Future-dated rows",
          data: monthly.map((item) => item.future_revenue),
          borderColor: palette[2],
          backgroundColor: `${palette[2]}22`,
          pointRadius: 1,
          borderWidth: 2,
          borderDash: [6, 4],
          spanGaps: false,
          tension: 0.18,
        },
      ],
    },
    chartOptions("Order month", "Revenue (unspecified units)", {
      scales: { x: { ticks: { maxTicksLimit: 12 } } },
    }),
  );

  const categories = payload.by_category;
  renderChart(
    "categoryChart",
    "bar",
    {
      labels: categories.map((item) => item.product_category),
      datasets: [
        {
          label: "Recorded revenue",
          data: categories.map((item) => item.revenue),
          backgroundColor: categories.map((_, index) => palette[index % palette.length]),
          borderRadius: 5,
        },
      ],
    },
    chartOptions("Product category", "Revenue (unspecified units)"),
  );

  renderChart(
    "revenueHistogramChart",
    "bar",
    {
      labels: payload.revenue_histogram.labels,
      datasets: [
        {
          label: "Order records",
          data: payload.revenue_histogram.counts,
          backgroundColor: `${palette[0]}bb`,
          borderRadius: 3,
        },
      ],
    },
    chartOptions("Revenue band (unspecified units)", "Number of orders", {
      scales: { x: { ticks: { maxRotation: 45 } } },
    }),
  );

  const regions = payload.by_region;
  renderChart(
    "regionChart",
    "bar",
    {
      labels: regions.map((item) => item.region),
      datasets: [
        {
          label: "Recorded revenue",
          data: regions.map((item) => item.revenue),
          backgroundColor: palette[0],
          borderRadius: 5,
        },
      ],
    },
    chartOptions("Revenue (unspecified units)", "Region", {
      indexAxis: "y",
      scales: { y: { grid: { display: false } } },
    }),
  );

  const frequency = payload.customer_analysis.order_frequency;
  renderChart(
    "customerFrequencyChart",
    "bar",
    {
      labels: frequency.map((item) => String(item.orders_per_customer)),
      datasets: [
        {
          label: "Customer IDs",
          data: frequency.map((item) => item.customers),
          backgroundColor: palette[1],
          borderRadius: 4,
        },
      ],
    },
    chartOptions("Distinct orders per customer ID", "Number of customer IDs"),
  );

  const payments = payload.by_payment_method;
  renderChart(
    "paymentChart",
    "doughnut",
    {
      labels: payments.map((item) => item.payment_method),
      datasets: [
        {
          label: "Orders",
          data: payments.map((item) => item.orders),
          backgroundColor: payments.map((_, index) => palette[index % palette.length]),
          borderWidth: 2,
          borderColor: "#ffffff",
        },
      ],
    },
    {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "62%",
      plugins: {
        legend: { position: "bottom", labels: { usePointStyle: true } },
        tooltip: { callbacks: { label: (context) => `${context.label}: ${formatNumber(context.raw)} orders` } },
      },
    },
  );

  const discounts = payload.discount_analysis;
  renderChart(
    "discountChart",
    "bar",
    {
      labels: discounts.map((item) => item.discount_band),
      datasets: [
        {
          label: "Average recorded revenue",
          data: discounts.map((item) => item.average_revenue),
          backgroundColor: palette[2],
          borderRadius: 5,
        },
      ],
    },
    chartOptions("Raw discount-value band", "Average revenue (unspecified units)"),
  );

  renderChart(
    "deliveryRegionChart",
    "bar",
    {
      labels: regions.map((item) => item.region),
      datasets: [
        {
          type: "bar",
          label: "Average delivery days",
          data: regions.map((item) => item.average_delivery_days),
          backgroundColor: `${palette[0]}bb`,
          borderRadius: 4,
          yAxisID: "y",
        },
        {
          type: "line",
          label: "Average rating",
          data: regions.map((item) => item.average_rating),
          borderColor: palette[2],
          backgroundColor: palette[2],
          pointRadius: 4,
          yAxisID: "y1",
        },
      ],
    },
    {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { title: { display: true, text: "Region" }, grid: { display: false } },
        y: {
          beginAtZero: true,
          title: { display: true, text: "Average delivery days" },
          position: "left",
          grid: { color: "#edf1f5" },
        },
        y1: {
          min: 1,
          max: 5,
          title: { display: true, text: "Average rating" },
          position: "right",
          grid: { drawOnChartArea: false },
        },
      },
    },
  );

  const scatterSets = payload.delivery_analysis.rating_scatter.map((group, index) => ({
    label: group.category,
    data: group.points,
    backgroundColor: `${palette[index % palette.length]}99`,
    pointRadius: 3,
  }));
  renderChart(
    "deliveryScatterChart",
    "scatter",
    { datasets: scatterSets },
    {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: {
          title: { display: true, text: "Delivery duration (days)" },
          beginAtZero: true,
          grid: { color: "#edf1f5" },
        },
        y: {
          title: { display: true, text: "Customer rating (1 to 5)" },
          min: 1,
          max: 5,
          grid: { color: "#edf1f5" },
        },
      },
    },
  );

  document.getElementById("lastUpdated").textContent =
    `Updated ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;
  document.getElementById("filterError").hidden = true;
};

const loadDashboard = async () => {
  const sequence = ++requestSequence;
  const errorBox = document.getElementById("filterError");
  errorBox.hidden = true;
  const query = new URLSearchParams();
  const startDate = document.getElementById("startDate").value;
  const endDate = document.getElementById("endDate").value;
  const region = document.getElementById("regionFilter").value;
  const category = document.getElementById("categoryFilter").value;
  if (startDate) query.set("start_date", startDate);
  if (endDate) query.set("end_date", endDate);
  if (region) query.set("region", region);
  if (category) query.set("category", category);

  try {
    const response = await fetch(`/api/dashboard-data?${query.toString()}`);
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || `Request failed (${response.status})`);
    }
    if (sequence === requestSequence) renderDashboard(payload);
  } catch (error) {
    if (sequence === requestSequence) {
      errorBox.textContent = `Unable to load dashboard data: ${error.message}`;
      errorBox.hidden = false;
      document.getElementById("lastUpdated").textContent = "Data unavailable";
    }
  }
};

document.getElementById("applyFilters").addEventListener("click", loadDashboard);
document.getElementById("resetFilters").addEventListener("click", () => {
  document.getElementById("startDate").value = "";
  document.getElementById("endDate").value = "";
  document.getElementById("regionFilter").value = "";
  document.getElementById("categoryFilter").value = "";
  loadDashboard();
});
document.getElementById("regionFilter").addEventListener("change", loadDashboard);
document.getElementById("categoryFilter").addEventListener("change", loadDashboard);
loadDashboard();
