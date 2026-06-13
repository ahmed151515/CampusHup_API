document.addEventListener("DOMContentLoaded", async () => {
    const API_BASE = "https://campus-hup-api--ahmedarafa20044.replit.app";

    const session =
        JSON.parse(
            sessionStorage.getItem("campusHubSession") ||
            localStorage.getItem("campusHubSession")
        ) || {};

    const tableBody = document.querySelector("table tbody");

    const groupId = "computer-science";

    const getGroupMembers = () => {
        return JSON.parse(localStorage.getItem(`group_${groupId}`)) || [];
    };

    const saveGroupMembers = (data) => {
        localStorage.setItem(`group_${groupId}`, JSON.stringify(data));
    };

    const loadStudents = async () => {
        try {
            const res = await fetch(`${API_BASE}/api/v1/accounts/students/`, {
                headers: {
                    Authorization: `Bearer ${session.accessToken}`,
                },
            });

            const students = await res.json();
            const members = getGroupMembers();

            const groupStudents = students.filter(s =>
                members.includes(s.college_id)
            );

            renderTable(groupStudents);

        } catch (err) {
            console.error(err);
        }
    };

    const renderTable = (students) => {
        tableBody.innerHTML = students.length
            ? students.map((s, i) => `
                <tr class="align-middle">
                    <td>${(i + 1).toString().padStart(2, "0")}</td>

                    <td class="text-capitalize">
                        <img class="pe-2" src="../../assets/icons/Frame 5024.png">
                        ${s.first_name} ${s.last_name}
                    </td>

                    <td>${s.college_id}</td>

                    <td class="text-center">
                        <img src="../../assets/icons/delete_icon_184061 18.png"
                             style="cursor:pointer"
                             onclick="removeStudent('${s.college_id}')">
                    </td>
                </tr>
            `).join("")
            : `<tr><td colspan="4" class="text-center">No members</td></tr>`;
    };

    window.addStudentToGroup = (collegeId) => {
        let members = getGroupMembers();

        if (!members.includes(collegeId)) {
            members.push(collegeId);
            saveGroupMembers(members);
            loadStudents();
        }
    };


    window.removeStudent = (collegeId) => {
        let members = getGroupMembers();

        members = members.filter(id => id !== collegeId);
        saveGroupMembers(members);
        loadStudents();
    };

    document.getElementById("addMembersBtn")?.addEventListener("click", () => {
        const id = prompt("Enter student college ID:");
        if (id) addStudentToGroup(id);
    });

    document.getElementById("closeGroupBtn")?.addEventListener("click", () => {
        alert("Close group clicked");
    });

    loadStudents();
});