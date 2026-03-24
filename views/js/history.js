const data = [
{
	name: "John Doe",
	date: "2026-03-20",
	checkIn: "08:00",
	checkOut: "17:00"
},
{
	name: "Sarah Ali",
	date: "2026-03-20",
	checkIn: "09:30",
	checkOut: "18:00"
},
{
	name: "Ahmed Ben",
	date: "2026-03-20",
	checkIn: "",
	checkOut: ""
}
];

function calculateHours(inTime, outTime){
	if(!inTime || !outTime) return "-";

	let start = new Date("1970-01-01T" + inTime);
	let end = new Date("1970-01-01T" + outTime);

	let diff = (end - start) / (1000 * 60 * 60);
	return diff.toFixed(1) + " h";
}

function getStatus(inTime){
	if(!inTime) return {text: "Absent", class: "absent"};

	if(inTime > "09:00") return {text: "Late", class: "late"};

	return {text: "Present", class: "present"};
}

function renderTable(list){
	const table = document.getElementById("historyTable");
	table.innerHTML = "";

	list.forEach(emp => {

		const status = getStatus(emp.checkIn);

		table.innerHTML += `
		<tr>
			<td class="employee">
				<img src="img/people.png">
				<span>${emp.name}</span>
			</td>
			<td>${emp.date}</td>
			<td>${emp.checkIn || "-"}</td>
			<td>${emp.checkOut || "-"}</td>
			<td>${calculateHours(emp.checkIn, emp.checkOut)}</td>
			<td><span class="status ${status.class}">${status.text}</span></td>
		</tr>
		`;
	});
}

renderTable(data);


/* SEARCH */
document.getElementById("searchInput").addEventListener("keyup", function(){

	const value = this.value.toLowerCase();

	const filtered = data.filter(emp =>
		emp.name.toLowerCase().includes(value)
	);

	renderTable(filtered);
});
