// Upload JD
document.getElementById('jdForm').onsubmit = async function(e) {
  e.preventDefault();
  const jdFile = document.getElementById('jdFile').files[0];
  const formData = new FormData();
  formData.append('jdFile', jdFile);

  const response = await fetch('/upload_jd', {
    method: 'POST',
    body: formData
  });
  const result = await response.json();
  alert(result.message || result.error);
};

// Upload Resume
document.getElementById('resumeForm').onsubmit = async function(e) {
  e.preventDefault();
  const resumeFile = document.getElementById('resumeFile').files[0];
  const formData = new FormData();
  formData.append('resumeFile', resumeFile);

  const response = await fetch('/upload_resume', {
    method: 'POST',
    body: formData
  });
  const result = await response.json();
  alert(result.message || result.error);
};

// Compare Button (keep only this one)
document.getElementById('compareBtn').onclick = async function() {
  const response = await fetch('/compare', {
    method: 'POST'
  });
  const result = await response.json();
  document.getElementById('results').innerHTML = `
    <h3>Relevance Score: ${result.relevance_score}%</h3>
    <p><strong>Fit Verdict:</strong> ${result.verdict || ''}</p>
    <p><strong>Missing Keywords:</strong> ${result.missing_keywords && result.missing_keywords.length > 0 ? result.missing_keywords.join(', ') : 'None'}</p>
    <p><strong>Feedback:</strong> ${result.feedback || ''}</p>
    <p>${result.message || result.error}</p>
  `;
};