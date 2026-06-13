// const fontSizes = [8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 36, 48, 72];
// let currentSizeIndex = 4;
// const zoomLevels = [50, 75, 100, 125, 150, 200];
// let zoomIndex = 2;

// window.applyFormat = function (command, value = null) {
//     const editor = document.getElementById('editor');
//     if (!editor) return;
//     editor.focus();
//     document.execCommand(command, false, value);
//     window.updateActiveStates();
// };

// window.getSizeIndex = function (px) {
//     const val = parseInt(px, 10);
//     if (val <= 10) return 1;
//     if (val <= 13) return 2;
//     if (val <= 16) return 3;
//     if (val <= 18) return 4;
//     if (val <= 24) return 5;
//     if (val <= 32) return 6;
//     return 7;
// };

// window.changeFontSize = function (delta) {
//     currentSizeIndex = Math.max(0, Math.min(fontSizes.length - 1, currentSizeIndex + delta));
//     const px = fontSizes[currentSizeIndex];
//     const fontSizeInput = document.getElementById('fontSizeInput');
//     if (fontSizeInput) fontSizeInput.value = px;
//     window.applyFormat('fontSize', window.getSizeIndex(px));
// };

// window.insertLink = function () {
//     const url = prompt('Enter URL:', 'https://');
//     if (url) window.applyFormat('createLink', url);
// };

// window.insertImage = function () {
//     const url = prompt('Enter image URL:', 'https://');
//     if (url) window.applyFormat('insertImage', url);
// };

// window.insertChecklist = function () {
//     const editor = document.getElementById('editor');
//     if (!editor) return;
//     editor.focus();

//     const label = document.createElement('label');
//     label.style.display = 'block';
//     label.style.marginBottom = '4px';

//     const checkbox = document.createElement('input');
//     checkbox.type = 'checkbox';
//     checkbox.style.marginRight = '6px';

//     label.appendChild(checkbox);
//     label.appendChild(document.createTextNode('Checklist item'));

//     const sel = window.getSelection();
//     if (sel && sel.rangeCount) {
//         const range = sel.getRangeAt(0);
//         range.insertNode(label);
//         range.collapse(false);
//     }
// };

// window.updateActiveStates = function () {
//     const cmds = ['bold', 'italic', 'underline', 'strikeThrough'];
//     const ids = ['btn-bold', 'btn-italic', 'btn-underline', 'btn-strikethrough'];
//     cmds.forEach((cmd, i) => {
//         const btn = document.getElementById(ids[i]);
//         if (!btn) return;
//         if (document.queryCommandState(cmd)) {
//             btn.classList.add('active');
//         } else {
//             btn.classList.remove('active');
//         }
//     });
// };

// window.toggleZoomMenu = function () {
//     zoomIndex = (zoomIndex + 1) % zoomLevels.length;
//     const z = zoomLevels[zoomIndex];
//     const zoomLabel = document.getElementById('zoomLabel');
//     const editor = document.getElementById('editor');
//     if (zoomLabel) zoomLabel.textContent = `${z}%`;
//     if (editor) editor.style.zoom = (z / 100).toString();
// };

// document.addEventListener('DOMContentLoaded', async () => {
//     if (window.loadCampusServices) {
//         try {
//             await window.loadCampusServices();
//         } catch (e) {
//             console.warn('Services load skipped', e);
//         }
//     }

//     const student = window.StudentAccess?.requireStudent?.();
//     if (!student) return;

//     const params = new URLSearchParams(window.location.search);
//     const sheetId = params.get('sheetId');

//     if (sheetId && window.InstructorSheetsState) {
//         const sheet = InstructorSheetsState.getSheetById(sheetId);
//         const courseId = StudentAccess.getCourseId(sheet);
//         if (courseId && !StudentAccess.requireCourseAccess(courseId)) return;
//     }

//     document.addEventListener('selectionchange', window.updateActiveStates);

//     const editor = document.getElementById('editor');
//     const draftKey = sheetId ? `studentSheetDraft_${sheetId}` : 'studentSheetDraft';
//     const draft = localStorage.getItem(draftKey);
//     if (editor && draft) editor.innerHTML = draft;

//     editor?.addEventListener('input', () => {
//         localStorage.setItem(draftKey, editor.innerHTML);
//     });

//     document.querySelector('.button1')?.addEventListener('click', () => {
//         const content = editor?.innerHTML.trim();

//         if (!content) {
//             alert('Please write sheet content before uploading.');
//             return;
//         }

//         const resolvedSheetId = sheetId || `student-sheet-${Date.now()}`;
//         const studentName = StudentAccess.getStudentFullName(student);
//         const studentId = StudentAccess.getStudentId(student);

//         if (window.SubmissionsService) {
//             SubmissionsService.addSheetSubmission({
//                 sheetId: resolvedSheetId,
//                 studentId,
//                 studentName,
//                 answers: content,
//                 timestamp: new Date().toISOString()
//             });
//         } else {
//             const submissions = JSON.parse(localStorage.getItem('sheetSubmissions') || '[]');
//             submissions.push({
//                 sheetId: resolvedSheetId,
//                 studentId,
//                 studentName,
//                 answers: content,
//                 timestamp: new Date().toISOString()
//             });
//             localStorage.setItem('sheetSubmissions', JSON.stringify(submissions));
//         }

//         const sheets = JSON.parse(localStorage.getItem('studentUploadedSheets') || '[]');
//         sheets.push({
//             sheetId: resolvedSheetId,
//             title: `Sheet ${sheets.length + 1}`,
//             content,
//             date: new Date().toISOString()
//         });
//         localStorage.setItem('studentUploadedSheets', JSON.stringify(sheets));
//         localStorage.removeItem(draftKey);

//         alert('Sheet submitted successfully!');
//         window.location.href = sheetId ? 'sheets-list.html' : 'sheets.html';
//     });
// });
