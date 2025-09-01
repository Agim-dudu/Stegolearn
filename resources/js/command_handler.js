// Fungsi untuk menjalankan cell
function runCell(cellId) {
    let code = editors[cellId].getValue(); // Ambil kode dari editor

    fetch('/evaluate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: code })
    })
    .then(response => response.json())
    .then(data => {
        let outputElement = document.getElementById(`output-${cellId}`);
        outputElement.innerHTML = ""; // Bersihkan output sebelumnya

        if (data.error) {
            outputElement.innerText = "Error: " + data.error;
        } else {
            outputElement.innerText = data.result; // Tampilkan hasil eksekusi teks

            // Jika ada gambar dari matplotlib, tampilkan di output
            if (data.image) {
                let img = document.createElement("img");
                img.src = data.image;
                img.alt = "Generated Plot";
                img.classList.add("max-w-64", "mt-2"); // Tambahkan styling jika perlu
                outputElement.appendChild(img);
            }

            // Perbarui daftar file setelah menjalankan kode
            fetchFiles();
        }
    })
    .catch(error => {
        let outputElement = document.getElementById(`output-${cellId}`);
        if (outputElement) {
            outputElement.innerText = "Error executing code!";
        }
        console.error("Execution error:", error);
    });
}
