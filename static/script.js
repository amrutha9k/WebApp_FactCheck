// static/script.js (Final, Robust Version)

document.getElementById('claim-form').addEventListener('submit', function(event) {
    event.preventDefault(); // Stop the page from reloading

    const form = event.target;
    const formData = new FormData(form);

    const spinner = document.getElementById('spinner');
    const resultsDiv = document.getElementById('results');

    // Reset and prepare the UI for a new request
    spinner.style.display = 'block';
    resultsDiv.style.display = 'none';
    resultsDiv.innerHTML = `
        <h2>Result</h2>
        <p><strong>Corrected Claim:</strong> <span id="corrected-claim"></span></p>
        <h3>Explanation:</h3>
        <p id="explanation"></p>
        <div id="evidence-image-container" style="display: none;">
            <h3>Evidence Image from Database:</h3>
            <img id="evidence-image" src="" alt="Evidence Image" style="max-width: 100%; height: auto;">
        </div>
        <h3>Sources:</h3>
        <ul id="sources-list"></ul>
    `; // Reset the inner HTML to its original state

    console.log("INFO: Form submitted. Sending request to /check...");

    fetch('/check', {
        method: 'POST',
        body: formData,
    })
    .then(response => {
        console.log("INFO: Received a response from the server.");
        console.log("DEBUG: Response Status:", response.status);
        console.log("DEBUG: Response OK:", response.ok);
        
        if (!response.ok) {
            // If the server sent an error status (like 404 or 500)
            throw new Error(`Server returned an error: ${response.status} ${response.statusText}`);
        }
        
        // If the server sent a success status (200), try to parse the JSON
        return response.json();
    })
    .then(data => {
        console.log("INFO: Successfully parsed JSON data from the server.");
        console.log("DEBUG: Received data:", data);

        // Now that we are SURE we have the data, update the page
        document.getElementById('corrected-claim').textContent = data.corrected_claim || "N/A";
        document.getElementById('explanation').textContent = data.explanation || "N/A";
        
        const sourcesList = document.getElementById('sources-list');
        sourcesList.innerHTML = ''; // Clear previous sources
        if (data.sources && data.sources.length > 0) {
            data.sources.forEach(source => {
                const li = document.createElement('li');
                const a = document.createElement('a');
                a.href = source;
                a.textContent = source;
                a.target = '_blank';
                li.appendChild(a);
                sourcesList.appendChild(li);
            });
        }

        const imageContainer = document.getElementById('evidence-image-container');
        const evidenceImage = document.getElementById('evidence-image');
        if (data.evidence_image_url) {
            console.log("INFO: Evidence image URL found. Setting image src to:", data.evidence_image_url);
            evidenceImage.src = data.evidence_image_url;
            imageContainer.style.display = 'block';
        } else {
            console.log("INFO: No evidence image URL found in the response.");
            imageContainer.style.display = 'none';
        }
        
        resultsDiv.style.display = 'block';
    })
    .catch(error => {
        // This block will now catch ANY error from the fetch, response check, or JSON parsing
        console.error('FATAL: An error occurred during the fetch operation:', error);
        
        const resultsContent = document.getElementById('results');
        resultsContent.style.display = 'block';
        resultsContent.innerHTML = `<h2 style="color:red;">An Error Occurred</h2>
                                    <p>The application failed to get or process the response from the backend.</p>
                                    <p><strong>Please open the Browser's Developer Console (Right-click -> Inspect -> Console) for technical details.</strong></p>`;
    })
    .finally(() => {
        // This block will always run, whether it succeeded or failed
        spinner.style.display = 'none';
        console.log("INFO: Fetch operation complete.");
    });
});