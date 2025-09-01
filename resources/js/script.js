let selectedCellNumber = 1;
let maxCellNumber = 1;
let editors = {};
let selectedFile = null;

document.addEventListener("DOMContentLoaded", function () {
    fetchFiles(); // Panggil saat halaman dimuat

    let fileList = document.getElementById("file-list");
    let contextMenu = document.getElementById("context-menu");

    // Klik kanan pada daftar file
    fileList.addEventListener("contextmenu", function (event) {
        event.preventDefault();
        let clickedItem = event.target.closest(".file-item");
        if (clickedItem) {
            let filename = clickedItem.getAttribute("data-filename");
            contextMenu.setAttribute("data-filename", filename);
            contextMenu.style.top = `${event.clientY}px`;
            contextMenu.style.left = `${event.clientX}px`;
            contextMenu.classList.remove("hidden");
        }
    });

    // Klik di luar menu
    document.addEventListener("click", function (event) {
        if (!event.target.closest("#context-menu")) {
            contextMenu.classList.add("hidden");
        }
    });
    
    document.getElementById("rename-file").addEventListener("click", function () {
        let filename = contextMenu.getAttribute("data-filename");
        
        // Split filename to get the name and extension separately
        let fileExtension = filename.split('.').pop();
        let fileNameWithoutExtension = filename.slice(0, filename.lastIndexOf('.'));
        
        let newFilename = prompt("Masukkan nama baru untuk file:", fileNameWithoutExtension);
        
        if (newFilename && newFilename !== fileNameWithoutExtension) {
            // Combine new name with original extension
            newFilename += '.' + fileExtension;
            
            // Check if file with the new name already exists
            if (fileExists(newFilename)) {
                alert("Nama file sudah ada. Silakan pilih nama lain.");
            } else {
                renameFile(filename, newFilename);
            }
        }
        
        contextMenu.classList.add("hidden");
    });
    
    // Function to check if the file exists
    function fileExists(newFilename) {
        let fileListItems = document.querySelectorAll(".file-item");
        for (let item of fileListItems) {
            if (item.getAttribute("data-filename") === newFilename) {
                return true; // File with the new name already exists
            }
        }
        return false; // No file found with the new name
    }

    // Delete
    document.getElementById("delete-file").addEventListener("click", function () {
        let filename = contextMenu.getAttribute("data-filename");
        let confirmDelete = confirm(`Apakah Anda yakin ingin menghapus ${filename}?`);
        if (confirmDelete) {
            deleteFile(filename);
        }
        contextMenu.classList.add("hidden");
    });

    // Copy Path
    document.getElementById("copy-path").addEventListener("click", function () {
        let filename = contextMenu.getAttribute("data-filename");
        let userId = document.body.getAttribute("data-user-id");
        let filePath = `resources/static/media/users/${userId}/${filename}`;

        navigator.clipboard.writeText(filePath).then(() => {
            alert("Path disalin ke clipboard: " + filePath);
        }).catch(err => {
            console.error("Gagal menyalin path:", err);
        });

        contextMenu.classList.add("hidden");
    });

    // Download
    document.getElementById("download-file").addEventListener("click", function () {
        let filename = contextMenu.getAttribute("data-filename");
        let userId = document.body.getAttribute("data-user-id");
        let downloadUrl = `/api/download-file/${userId}/${filename}`;

        const link = document.createElement("a");
        link.href = downloadUrl;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        contextMenu.classList.add("hidden");
    });
});


// Upload file
document.getElementById("uploadButton").addEventListener("click", function () {
    // Memastikan bahwa file input terklik saat tombol upload ditekan
    document.getElementById("fileInput").click();
});

document.getElementById("fileInput").addEventListener("change", function () {
    let file = this.files[0];
    if (!file) return;

    // Membatasi ukuran file maksimal (misalnya 5MB)
    const maxFileSize = 5 * 1024 * 1024; // 5MB
    if (file.size > maxFileSize) {
        alert("Ukuran file terlalu besar. Maksimal ukuran file adalah 5MB.");
        return;
    }

    // Memeriksa format file (hanya JPG, JPEG, dan PNG yang diperbolehkan)
    const allowedFormats = ["image/jpeg", "image/png"];
    if (!allowedFormats.includes(file.type)) {
        alert("Format file tidak didukung. Harap unggah file dengan format JPG, JPEG, atau PNG.");
        return;
    }

    let userId = document.body.getAttribute("data-user-id");
    let formData = new FormData();
    formData.append("file", file);

    fetch(`/api/upload-file/${userId}`, {
            method: "POST",
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            alert(data.message);
            fetchFiles();
        })
        .catch(err => {
            console.error("Upload error:", err);
            alert("Gagal mengunggah file.");
        });
});


function renameFile(oldName, newName) {
    let userId = document.body.getAttribute("data-user-id");

    fetch(`/api/rename-file/${userId}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                old_name: oldName,
                new_name: newName
            })
        })
        .then(response => response.json())
        .then(data => {
            alert(data.message);
            fetchFiles();
        })
        .catch(error => console.error("Error renaming file:", error));
}

function deleteFile(filename) {
    let userId = document.body.getAttribute("data-user-id");

    fetch(`/api/delete-file/${userId}/${filename}`, {
            method: "DELETE"
        })
        .then(response => response.json())
        .then(data => {
            alert(data.message);
            fetchFiles();
        })
        .catch(error => console.error("Error deleting file:", error));
}

function fetchFiles() {
    let userId = document.body.getAttribute("data-user-id");
    let fileList = document.getElementById("file-list");

    fetch(`/api/files/${userId}`)
        .then(response => response.json())
        .then(data => {
            fileList.innerHTML = "";
            if (data.files && data.files.length > 0) {
                data.files.forEach(file => {
                    let li = document.createElement("li");
                    li.className = "file-item flex items-center bg-gray-100 text-black px-4 py-1 hover:bg-gray-300 cursor-pointer relative";
                    li.setAttribute("data-filename", file);

                    li.innerHTML = `
                        <ion-icon name="document-text" class="text-lg flex-shrink-0 mr-2"></ion-icon>
                        <span class="truncate w-full block overflow-hidden whitespace-nowrap text-xs">${file}</span>
                    `;

                    fileList.appendChild(li);
                });
            } else {
                fileList.innerHTML = `
                    <li class="file-item flex items-center bg-white text-black px-4 py-1 hover:bg-gray-300 cursor-pointer relative">
                        <ion-icon name="document-text" class="text-lg flex-shrink-0 mr-2"></ion-icon>
                        <span class="truncate w-full block overflow-hidden whitespace-nowrap text-xs">Tidak ada file.</span>
                    </li>
                `;
            }
        })
        .catch(error => console.error("Error fetching file list:", error));
}

function createEditor(textareaId) {
    let textarea = document.getElementById(textareaId);
    let editor = CodeMirror.fromTextArea(textarea, {
        mode: "python",
        theme: "dracula",
        lineNumbers: true,
        matchBrackets: true,
        indentUnit: 4,
        autoCloseBrackets: true,
        extraKeys: {
            "Tab": "indentMore"
        }
    });

    editor.setSize("100%", "auto");
    return editor;
}

function addCell() {
    maxCellNumber++;

    document.getElementById("cell-list").insertAdjacentHTML('beforeend',
        `<div class="flex flex-row items-start space-x-2 bg-gray-300 p-2 rounded" id="cell-${maxCellNumber}">
            <button onclick="runCell(${maxCellNumber})" class="text-blue-500 hover:text-blue-300">
                <i class="fas fa-play-circle text-2xl"></i>
            </button>
            <div class="cell w-full bg-white" onclick="selectCell(this)">
                <textarea id="editor-${maxCellNumber}" class="w-full h-32 border rounded-md p-2"></textarea>
                <div id="output-${maxCellNumber}" class="output bg-gray-200 p-2"></div>
            </div>
            <button onclick="deleteCell(${maxCellNumber})" class="text-red-500 hover:text-red-700">
                <i class="fas fa-trash text-xl"></i>
            </button>
        </div>`);

    editors[maxCellNumber] = createEditor(`editor-${maxCellNumber}`);
}

function deleteCell(cellId) {
    let cellElement = document.getElementById(`cell-${cellId}`);
    if (cellElement) {
        cellElement.remove();
        delete editors[cellId];
    }
}

function downloadNotebook() {
    let notebook = {
        "cells": [],
        "metadata": {},
        "nbformat": 4,
        "nbformat_minor": 5
    };

    Object.keys(editors).forEach(cellId => {
        let code = editors[cellId].getValue();
        let cell = {
            "cell_type": "code",
            "execution_count": null,
            "metadata": {},
            "outputs": [],
            "source": code.split("\n").map(line => line + "\n")
        };
        notebook.cells.push(cell);
    });

    let notebookJSON = JSON.stringify(notebook, null, 2);
    let blob = new Blob([notebookJSON], {
        type: "application/json"
    });
    let a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "notebook.ipynb";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

// Inisialisasi editor pertama
editors[1] = createEditor("editor-1");