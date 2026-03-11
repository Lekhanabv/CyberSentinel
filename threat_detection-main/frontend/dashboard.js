let alertHistory = []
let alertInterval = null

async function loadThreats(){

let response = await fetch("http://127.0.0.1:5000/threats")
let data = await response.json()

let table = document.getElementById("threatTable")
table.innerHTML=""

data.forEach(item => {

let severity = "medium"

let conf = parseFloat(item.confidence)

if(conf >= 90) severity="critical"
else if(conf >= 80) severity="high"

let row = `
<tr>
<td>${item.text}</td>
<td class="${severity}">${item.threat}</td>
<td>${item.confidence}</td>
</tr>
`

table.innerHTML += row

})

}


function createAlert(){

let alerts = [
{ text:"Sensitive database access detected", category:"credential_leak", confidence:"91.3%" },
{ text:"Enterprise authentication tokens leaked", category:"credential_leak", confidence:"88.6%" },
{ text:"Unauthorized financial transaction pattern detected", category:"financial_fraud", confidence:"92.1%" },
{ text:"Dark web marketplace selling company login credentials", category:"credential_leak", confidence:"95.4%" },
{ text:"Phishing infrastructure targeting banking users discovered", category:"phishing", confidence:"90.8%" }
]

let alert = alerts[Math.floor(Math.random()*alerts.length)]

alertHistory.unshift(alert)

showLiveAlert(alert)

updateAlertHistory()

}


function updateAlertHistory(){

let table = document.getElementById("alertHistory")
table.innerHTML=""

alertHistory.slice(0,20).forEach(a => {

let row = `
<tr>
<td>${a.text}</td>
<td style="color:#ff7b00">${a.category}</td>
<td>${a.confidence}</td>
</tr>
`

table.innerHTML += row

})

}


function showLiveAlert(alert){

let banner = document.getElementById("liveAlert")

banner.innerHTML =
`🚨 ${alert.category.toUpperCase()} | ${alert.text} | Confidence: ${alert.confidence}`

}


function startAlerts(){

if(alertInterval === null){

alertInterval = setInterval(createAlert,3000)

}

}


function pauseAlerts(){

if(alertInterval !== null){

clearInterval(alertInterval)

alertInterval = null

}

}


/* load threats from backend */
loadThreats()