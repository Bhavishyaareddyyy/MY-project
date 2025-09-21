document.addEventListener('DOMContentLoaded', () => {
  const compareBtn = document.getElementById('compareBtn');
  const resultsDiv = document.getElementById('results');

  compareBtn.addEventListener('click', async () => {
    resultsDiv.innerHTML = '<p>Comparing... Please wait.</p>';

    try {
      const response = await fetch('/compare', {
        method: 'POST',
      });

      const data = await response.json();

      if (response.ok) {
        resultsDiv.innerHTML = `
          <p><strong>Relevance Score:</strong> ${data.relevance_score}%</p>
          <p>${data.message}</p>
        `;
      } else {
        resultsDiv.innerHTML = `<p style="color:red;">Error: ${data.error || 'Comparison failed'}</p>`;
      }
    } catch (error) {
      resultsDiv.innerHTML = `<p style="color:red;">Error: ${error.message}</p>`;
    }
  });
});
