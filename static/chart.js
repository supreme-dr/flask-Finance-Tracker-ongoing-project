document.addEventListener("DOMContentLoaded", () => {
  const canvas = document.getElementById("financeChart");

  if (!canvas || !window.financeData) return;

  const { income, expense } = window.financeData;

  new Chart(canvas, {
    type: "doughnut",
    data: {
      labels: ["Income", "Expense"],
      datasets: [
        {
          data: [income, expense],
          borderWidth: 0
        }
      ]
    },
    options: {
      responsive: true,
      cutout: "70%",
      plugins: {
        legend: {
          position: "bottom"
        },
        tooltip: {
          callbacks: {
            label: (context) => `₦${context.parsed}`
          }
        }
      }
    }
  });
});
