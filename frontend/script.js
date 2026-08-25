// ============================================================
// ELEMENTS
// ============================================================

const fileInput =
    document.getElementById("fileInput");

const dropZone =
    document.getElementById("dropZone");

const fileName =
    document.getElementById("fileName");

const uploadBtn =
    document.getElementById("uploadBtn");

const startBtn =
    document.getElementById("startBtn");

const downloadBtn =
    document.getElementById("downloadBtn");

const statusEl =
    document.getElementById("statusBadge");

const progressEl =
    document.getElementById("progress");

const progressFill =
    document.getElementById("progressFill");

const logEl =
    document.getElementById("log");

const contactsEl =
    document.getElementById("contacts");

const completedCountEl =
    document.getElementById("completedCount");

const flaggedCountEl =
    document.getElementById("flaggedCount");

const avgConfidenceEl =
    document.getElementById("avgConfidence");

const resultsBody =
    document.getElementById("resultsBody");

const refreshBtn =
    document.getElementById("refreshBtn");

const searchInput =
    document.getElementById("searchInput");

const visibleCount =
    document.getElementById("visibleCount");

const clearLogBtn =
    document.getElementById("clearLogBtn");

const stepUpload =
    document.getElementById("stepUpload");

const stepProcess =
    document.getElementById("stepProcess");

const stepComplete =
    document.getElementById("stepComplete");

const toast =
    document.getElementById("toast");

const toastMessage =
    document.getElementById("toastMessage");


// ============================================================
// STATE
// ============================================================

let selectedFile = null;

let allResults = [];


// ============================================================
// FILE SELECT
// ============================================================

dropZone.addEventListener(
    "click",
    () => {

        fileInput.click();

    }
);


// ============================================================
// FILE INPUT
// ============================================================

fileInput.addEventListener(
    "change",
    () => {

        if (!fileInput.files.length) {

            return;

        }

        selectedFile =
            fileInput.files[0];

        showFile();

    }
);


// ============================================================
// DRAG OVER
// ============================================================

dropZone.addEventListener(
    "dragover",
    event => {

        event.preventDefault();

        dropZone.classList.add(
            "dragging"
        );

    }
);


// ============================================================
// DRAG LEAVE
// ============================================================

dropZone.addEventListener(
    "dragleave",
    () => {

        dropZone.classList.remove(
            "dragging"
        );

    }
);


// ============================================================
// DROP
// ============================================================

dropZone.addEventListener(
    "drop",
    event => {

        event.preventDefault();

        dropZone.classList.remove(
            "dragging"
        );

        const files =
            event.dataTransfer.files;

        if (!files.length) {

            return;

        }

        selectedFile =
            files[0];

        fileInput.files =
            files;

        showFile();

    }
);


// ============================================================
// SHOW FILE
// ============================================================

function showFile() {

    if (!selectedFile) {

        return;

    }


    fileName.textContent =
        selectedFile.name;


    logEl.textContent =
        `Selected file: ${selectedFile.name}\n\n` +
        `Ready to upload.`;


    updateStep(
        "upload",
        true
    );


    showToast(
        "Excel file selected."
    );

}


// ============================================================
// UPLOAD
// ============================================================

uploadBtn.addEventListener(
    "click",
    async () => {

        if (!selectedFile) {

            showToast(
                "Please select an Excel file first."
            );

            return;

        }


        const formData =
            new FormData();

        formData.append(
            "file",
            selectedFile
        );


        setStatus(
            "processing",
            "Uploading..."
        );


        logEl.textContent =
            "Uploading Excel file...\n";


        uploadBtn.disabled =
            true;


        try {

            const response =
                await fetch(
                    "/upload",
                    {
                        method: "POST",
                        body: formData
                    }
                );


            const data =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    data.error ||
                    "Upload failed."
                );

            }


            if (!data.success) {

                throw new Error(
                    data.error ||
                    "Upload failed."
                );

            }


            setStatus(
                "completed",
                "Ready"
            );


            logEl.textContent +=
                "\nUpload completed successfully.";


            startBtn.disabled =
                false;


            updateStep(
                "upload",
                true
            );


            showToast(
                "Excel uploaded successfully."
            );


            // Load existing results
            await loadResults();


        } catch (error) {

            console.error(
                "Upload error:",
                error
            );


            setStatus(
                "failed",
                "Error"
            );


            logEl.textContent +=
                "\n\nERROR: " +
                error.message;


            showToast(
                error.message
            );


        } finally {

            uploadBtn.disabled =
                false;

        }

    }
);


// ============================================================
// START ENRICHMENT
// ============================================================

startBtn.addEventListener(
    "click",
    async () => {

        if (!selectedFile) {

            showToast(
                "Please upload a file first."
            );

            return;

        }


        startBtn.disabled =
            true;

        uploadBtn.disabled =
            true;


        downloadBtn.classList.add(
            "hidden"
        );


        setStatus(
            "processing",
            "Processing..."
        );


        setProgress(
            10
        );


        updateStep(
            "process",
            true
        );


        logEl.textContent =
            "Starting LinkedIn enrichment...\n\n";


        try {

            const response =
                await fetch(
                    "/start",
                    {
                        method: "POST"
                    }
                );


            const data =
                await response.json();


            if (data.stdout) {

                logEl.textContent +=
                    data.stdout;

            }


            if (data.stderr) {

                logEl.textContent +=
                    "\n\nERRORS:\n" +
                    data.stderr;

            }


            if (data.success) {

                setStatus(
                    "completed",
                    "Completed"
                );


                setProgress(
                    100
                );


                updateStep(
                    "complete",
                    true
                );


                downloadBtn.classList.remove(
                    "hidden"
                );


                logEl.textContent +=
                    "\n\n--------------------------------\n" +
                    "DONE — output.csv is ready.\n";


                showToast(
                    "Enrichment completed successfully."
                );


                await loadResults();


            } else {

                setStatus(
                    "failed",
                    "Failed"
                );


                logEl.textContent +=
                    "\n\nProcessing failed.";


                showToast(
                    "Enrichment failed."
                );

            }


        } catch (error) {

            console.error(
                "Start error:",
                error
            );


            setStatus(
                "failed",
                "Error"
            );


            logEl.textContent +=
                "\n\nERROR: " +
                error.message;


            showToast(
                error.message
            );


        } finally {

            startBtn.disabled =
                false;

            uploadBtn.disabled =
                false;

        }

    }
);


// ============================================================
// LOAD RESULTS
// ============================================================

async function loadResults() {

    try {

        const response =
            await fetch(
                "/results",
                {
                    cache: "no-store"
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.error ||
                "Failed to load results."
            );

        }


        if (!data.success) {

            throw new Error(
                data.error ||
                "Failed to load results."
            );

        }


        allResults =
            Array.isArray(data.data)
                ? data.data
                : [];


        updateStatistics(
            allResults
        );


        renderResults(
            allResults
        );


    } catch (error) {

        console.error(
            "Results error:",
            error
        );


        allResults = [];


        resultsBody.innerHTML = `

            <tr class="empty-row">

                <td colspan="13">

                    <div class="empty-state">

                        <div class="empty-icon">
                            !
                        </div>

                        <strong>
                            Failed to load results
                        </strong>

                        <span>
                            ${escapeHtml(error.message)}
                        </span>

                    </div>

                </td>

            </tr>

        `;


        visibleCount.textContent =
            "0";

    }

}


// ============================================================
// UPDATE STATISTICS
// ============================================================

function updateStatistics(
    records
) {

    const total =
        records.length;


    let flagged =
        0;


    let confidenceTotal =
        0;


    let confidenceCount =
        0;


    records.forEach(
        record => {

            const flag =
                String(
                    record["Flag"] ||
                    ""
                ).trim().toUpperCase();


            if (flag === "YES") {

                flagged++;

            }


            const confidence =
                parseFloat(
                    record["Confidence"]
                );


            if (!isNaN(confidence)) {

                confidenceTotal +=
                    confidence;

                confidenceCount++;

            }

        }
    );


    const avg =
        confidenceCount > 0
            ? confidenceTotal /
            confidenceCount
            : 0;


    contactsEl.textContent =
        total;


    completedCountEl.textContent =
        total;


    flaggedCountEl.textContent =
        flagged;


    avgConfidenceEl.textContent =
        formatConfidence(
            avg
        );

}


// ============================================================
// RENDER RESULTS
// ============================================================

function renderResults(
    records
) {

    resultsBody.innerHTML =
        "";


    if (
        !records ||
        records.length === 0
    ) {

        resultsBody.innerHTML = `

            <tr class="empty-row">

                <td colspan="13">

                    <div class="empty-state">

                        <div class="empty-icon">
                            ☷
                        </div>

                        <strong>
                            No enriched contacts yet
                        </strong>

                        <span>
                            Upload an Excel file and start enrichment.
                        </span>

                    </div>

                </td>

            </tr>

        `;


        visibleCount.textContent =
            "0";


        return;

    }


    records.forEach(
        record => {

            const row =
                document.createElement(
                    "tr"
                );


            // ---------------------------------------------
            // VALUES
            // ---------------------------------------------

            const name =
                escapeHtml(
                    record["Name"] ||
                    record["Full Name"] ||
                    ""
                );


            const organization =
                escapeHtml(
                    record["Organization"] ||
                    ""
                );


            const title =
                escapeHtml(
                    record["Title"] ||
                    ""
                );


            const city =
                escapeHtml(
                    record["City"] ||
                    ""
                );


            const department =
                escapeHtml(
                    record["Department"] ||
                    ""
                );


            const bucket =
                escapeHtml(
                    record["Department Bucket"] ||
                    ""
                );


            const subFunction =
                escapeHtml(
                    record["Sub Function"] ||
                    ""
                );


            const background =
                escapeHtml(
                    record["Background"] ||
                    ""
                );


            const localContext =
                escapeHtml(
                    record["Local Context"] ||
                    ""
                );


            const flagReason =
                escapeHtml(
                    record["Flag Reason"] ||
                    ""
                );


            const linkedin =
                String(
                    record["LinkedIn URL"] ||
                    ""
                ).trim();


            const flag =
                String(
                    record["Flag"] ||
                    ""
                ).trim().toUpperCase();


            const confidence =
                parseFloat(
                    record["Confidence"]
                );


            // ---------------------------------------------
            // CONFIDENCE
            // ---------------------------------------------

            let confidencePercent =
                0;


            if (!isNaN(confidence)) {

                confidencePercent =
                    confidence <= 1
                        ? confidence * 100
                        : confidence;

            }


            confidencePercent =
                Math.max(
                    0,
                    Math.min(
                        100,
                        confidencePercent
                    )
                );


            const confidenceText =
                Math.round(
                    confidencePercent
                ) + "%";


            // ---------------------------------------------
            // LINKEDIN
            // ---------------------------------------------

            let linkedinHtml =
                "-";


            if (linkedin) {

                linkedinHtml = `

                    <a
                        class="linkedin-btn"
                        href="${escapeHtml(linkedin)}"
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        in&nbsp; View
                    </a>

                `;

            }


            // ---------------------------------------------
            // FLAG
            // ---------------------------------------------

            const flagClass =
                flag === "NO"
                    ? "flag-no"
                    : "flag-yes";


            const flagText =
                flag ||
                "-";


            // ---------------------------------------------
            // NAME
            // ---------------------------------------------

            const contactHtml = `

                <div class="contact-name">
                    ${name || "-"}
                </div>

            `;


            // ---------------------------------------------
            // ROW
            // ---------------------------------------------

            row.innerHTML = `

                <td>
                    ${contactHtml}
                </td>


                <td>
                    ${organization || "-"}
                </td>


                <td>
                    ${title || "-"}
                </td>


                <td>
                    ${city || "-"}
                </td>


                <td>
                    ${department || "-"}
                </td>


                <td>

                    ${bucket
                    ? `
                            <span class="badge badge-blue">
                                ${bucket}
                            </span>
                          `
                    : "-"
                }

                </td>


                <td>
                    ${subFunction || "-"}
                </td>


                <td>

                    <div class="confidence">

                        <div class="confidence-bar">

                            <div
                                class="confidence-fill"
                                style="width:${confidencePercent}%"
                            ></div>

                        </div>

                        <span>
                            ${confidenceText}
                        </span>

                    </div>

                </td>


                <td>

                    <span
                        class="flag ${flagClass}"
                    >
                        ${flagText}
                    </span>

                </td>


                <td
                    class="long-text flag-reason"
                    title="${flagReason}"
                >

                    ${flagReason
                    ? flagReason
                    : "-"
                }

                </td>


                <td>
                    ${linkedinHtml}
                </td>


                <td
                    class="long-text"
                    title="${background}"
                >
                    ${background || "-"}
                </td>


                <td
                    class="long-text"
                    title="${localContext}"
                >
                    ${localContext || "-"}
                </td>

            `;


            resultsBody.appendChild(
                row
            );

        }
    );


    visibleCount.textContent =
        records.length;

}


// ============================================================
// SEARCH / FILTER
// ============================================================

if (searchInput) {

    searchInput.addEventListener(
        "input",
        () => {

            const query =
                searchInput.value
                    .toLowerCase()
                    .trim();


            if (!query) {

                renderResults(
                    allResults
                );

                return;

            }


            const filtered =
                allResults.filter(
                    record => {

                        const searchable = [

                            record["Name"],

                            record["Organization"],

                            record["Title"],

                            record["City"],

                            record["Department"],

                            record["Department Bucket"],

                            record["Sub Function"],

                            record["Flag"],

                            record["Flag Reason"],

                            record["Background"],

                            record["Local Context"]

                        ]
                            .join(" ")
                            .toLowerCase();


                        return searchable.includes(
                            query
                        );

                    }
                );


            renderResults(
                filtered
            );

        }
    );

}


// ============================================================
// REFRESH
// ============================================================

if (refreshBtn) {

    refreshBtn.addEventListener(
        "click",
        async () => {

            refreshBtn.disabled =
                true;


            refreshBtn.textContent =
                "↻ Loading...";


            await loadResults();


            refreshBtn.disabled =
                false;


            refreshBtn.textContent =
                "↻ Refresh";


            showToast(
                "Results refreshed."
            );

        }
    );

}


// ============================================================
// CLEAR LOG
// ============================================================

if (clearLogBtn) {

    clearLogBtn.addEventListener(
        "click",
        () => {

            logEl.textContent =
                "Log cleared.\n";

        }
    );

}


// ============================================================
// SET STATUS
// ============================================================

function setStatus(
    type,
    text
) {

    if (!statusEl) {

        return;

    }


    statusEl.className =
        `status-badge ${type}`;


    statusEl.innerHTML = `

        <span></span>

        ${escapeHtml(text)}

    `;

}


// ============================================================
// SET PROGRESS
// ============================================================

function setProgress(
    value
) {

    const safeValue =
        Math.max(
            0,
            Math.min(
                100,
                Number(value) || 0
            )
        );


    progressEl.textContent =
        `${safeValue}%`;


    progressFill.style.width =
        `${safeValue}%`;

}


// ============================================================
// PROCESS STEPS
// ============================================================

function updateStep(
    step,
    active
) {

    if (step === "upload") {

        if (active) {

            stepUpload.classList.add(
                "complete"
            );

        }

    }


    if (step === "process") {

        if (active) {

            stepProcess.classList.add(
                "active"
            );

        }

    }


    if (step === "complete") {

        if (active) {

            stepProcess.classList.remove(
                "active"
            );

            stepProcess.classList.add(
                "complete"
            );


            stepComplete.classList.add(
                "complete"
            );

        }

    }

}


// ============================================================
// FORMAT CONFIDENCE
// ============================================================

function formatConfidence(
    value
) {

    let percent =
        Number(value) || 0;


    if (percent <= 1) {

        percent *= 100;

    }


    percent =
        Math.max(
            0,
            Math.min(
                100,
                percent
            )
        );


    return (
        Math.round(percent) +
        "%"
    );

}


// ============================================================
// ESCAPE HTML
// ============================================================

function escapeHtml(
    value
) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    return String(value)

        .replace(
            /&/g,
            "&amp;"
        )

        .replace(
            /</g,
            "&lt;"
        )

        .replace(
            />/g,
            "&gt;"
        )

        .replace(
            /"/g,
            "&quot;"
        )

        .replace(
            /'/g,
            "&#039;"
        );

}


// ============================================================
// TOAST
// ============================================================

let toastTimer = null;


function showToast(
    message
) {

    if (!toast) {

        return;

    }


    toastMessage.textContent =
        message;


    toast.classList.add(
        "show"
    );


    clearTimeout(
        toastTimer
    );


    toastTimer =
        setTimeout(
            () => {

                toast.classList.remove(
                    "show"
                );

            },
            3000
        );

}


// ============================================================
// INITIAL LOAD
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadResults();

    }
);
