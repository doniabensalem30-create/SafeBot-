const addModal = document.getElementById("addModal");
const modifyModal = document.getElementById("modifyModal");
const content = document.getElementById("content");
// LOAD SIDEBAR
fetch("sidebar.html")
.then(res => res.text())
.then(data => {
	document.getElementById("sidebar-container").innerHTML = data;

	// بعد ما يتحمل، نفعّل الزر
	initMenu();
});

// LOAD NAVBAR
fetch("navbar.html")
.then(res => res.text())
.then(data => {
	document.getElementById("navbar-container").innerHTML = data;

	// نعاود نفعّل (باش نكونو safe)
	initMenu();
});


function closeAdd(){
	addModal.style.display = "none";
	content.classList.remove("blur");
}

/* ================= MODIFY ================= */

function openModify(fname,lname,email,phone,dept){

	modifyModal.style.display = "flex";
	content.classList.add("blur");

	document.getElementById("edit_fname").value = fname;
	document.getElementById("edit_lname").value = lname;
	document.getElementById("edit_email").value = email;
	document.getElementById("edit_phone").value = phone;
	document.getElementById("edit_dept").value = dept;
}

function closeModify(){
	modifyModal.style.display = "none";
	content.classList.remove("blur");
}

/* ================= CLICK OUTSIDE ================= */

window.onclick = function(e){
	if(e.target === addModal){
		closeAdd();
	}
	if(e.target === modifyModal){
		closeModify();
	}
}

/* ================= CAMERA ================= */

const video = document.getElementById('camera');

if(video){
	navigator.mediaDevices.getUserMedia({ video: true })
	.then(stream => {
		video.srcObject = stream;
	});
}

function takePhoto(){

	const canvas = document.getElementById("snapshot");
	const context = canvas.getContext("2d");

	context.drawImage(video, 0, 0, canvas.width, canvas.height);

	const image = canvas.toDataURL("image/png");

	document.getElementById("preview").src = image;
}
