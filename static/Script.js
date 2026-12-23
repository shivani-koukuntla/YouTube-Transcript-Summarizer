/*
==========================================================
YouTube AI Assistant using RAG
script.js

Author: Shivani
==========================================================
*/

document.addEventListener("DOMContentLoaded", function () {

    const videoForm = document.getElementById("videoForm");
    const questionForm = document.getElementById("questionForm");

    const loadingSection = document.getElementById("loadingSection");

    const processBtn = document.getElementById("processBtn");
    const askBtn = document.getElementById("askBtn");

    /////////////////////////////////////////////////////////
    // Process Video
    /////////////////////////////////////////////////////////

    if (videoForm) {

        videoForm.addEventListener("submit", function () {

            loadingSection.style.display = "block";

            processBtn.disabled = true;

            processBtn.innerHTML =
                '<i class="fa-solid fa-spinner fa-spin"></i> Processing...';

        });

    }

    /////////////////////////////////////////////////////////
    // Ask Question
    /////////////////////////////////////////////////////////

    if (questionForm) {

        questionForm.addEventListener("submit", function () {

            askBtn.disabled = true;

            askBtn.innerHTML =
                '<i class="fa-solid fa-spinner fa-spin"></i> Thinking...';

        });

    }

});


/////////////////////////////////////////////////////////
// Copy Text
/////////////////////////////////////////////////////////

function copyText(elementId) {

    const element = document.getElementById(elementId);

    if (!element) {

        showToast("Nothing to copy", false);

        return;

    }

    const text = element.innerText;

    navigator.clipboard.writeText(text)

        .then(function () {

            showToast("Copied successfully!");

        })

        .catch(function () {

            showToast("Copy failed", false);

        });

}


/////////////////////////////////////////////////////////
// Toast Notification
/////////////////////////////////////////////////////////

function showToast(message, success = true) {

    let toast = document.getElementById("toast");

    if (!toast) {

        toast = document.createElement("div");

        toast.id = "toast";

        document.body.appendChild(toast);

    }

    toast.innerText = message;

    toast.className = success ? "toast success" : "toast error";

    toast.style.display = "block";

    setTimeout(function () {

        toast.style.display = "none";

    }, 2500);

}


/////////////////////////////////////////////////////////
// Auto Scroll to Answer
/////////////////////////////////////////////////////////

window.onload = function () {

    const answer = document.getElementById("answerContent");

    if (answer) {

        answer.scrollIntoView({

            behavior: "smooth",

            block: "start"

        });

    }

};


/////////////////////////////////////////////////////////
// URL Validation
/////////////////////////////////////////////////////////

function isValidYouTubeURL(url) {

    const regex =
        /^(https?\:\/\/)?(www\.youtube\.com|youtu\.be)\/.+$/;

    return regex.test(url);

}


/////////////////////////////////////////////////////////
// Validate Before Submit
/////////////////////////////////////////////////////////

const videoForm = document.getElementById("videoForm");

if (videoForm) {

    videoForm.addEventListener("submit", function (event) {

        const input = document.querySelector("input[name='video_url']");

        if (!isValidYouTubeURL(input.value.trim())) {

            event.preventDefault();

            showToast("Please enter a valid YouTube URL", false);

            return;

        }

    });

}


/////////////////////////////////////////////////////////
// Character Counter (Question)
/////////////////////////////////////////////////////////

const questionInput = document.querySelector(
    "input[name='question']"
);

if (questionInput) {

    questionInput.setAttribute("maxlength", "300");

    questionInput.addEventListener("input", function () {

        console.log(
            "Characters:",
            questionInput.value.length
        );

    });

}


/////////////////////////////////////////////////////////
// Keyboard Shortcut
/////////////////////////////////////////////////////////

document.addEventListener("keydown", function (event) {

    if (event.ctrlKey && event.key === "Enter") {

        if (questionInput) {

            questionInput.form.submit();

        }

    }

});


/////////////////////////////////////////////////////////
// End
/////////////////////////////////////////////////////////