# Quickstart Validation Guide

This guide describes how to run and validate the Admin Core Management features after implementation.

## Prerequisites
- Local backend server must be running at `http://127.0.0.1:8000/`.
- Valid Admin credentials to log in.

## Step 1: Start the Frontend
```bash
npm run dev
```
Navigate to `http://localhost:5173/` (or the port outputted by Vite).

## Step 2: Login and Dashboard
1. Log in with an Admin account.
2. Ensure you are redirected to the Admin Dashboard and can see the high-level layout.

## Step 3: Test Department CRUD and Constraints
1. Navigate to **Departments**.
2. Click "Create Department". Ensure the modal dialog opens.
3. Fill out the form and submit. Verify the new department appears in the list.
4. Try to delete a Department that already has Faculty associated with it. Ensure the UI blocks the action and displays an error message.

## Step 4: Test Soft Deletes (Student/Faculty)
1. Navigate to **Students**.
2. Select an active student and trigger the "Deactivate" (delete) action.
3. Check the network tab in DevTools: The request MUST be a `PATCH` to `/accounts/students/{college_id}/` with payload `{"is_active": false}`.
4. It MUST NOT be a `DELETE` request.

## Step 5: Test Client-Side Pagination
1. Navigate to **Courses**.
2. Assuming there are multiple courses, verify that all courses are loaded via a single GET request.
3. Use the pagination controls at the bottom of the table to switch pages instantly without triggering another network request.

## Step 6: Test Curriculum Board
1. Navigate to **Curriculum Board**.
2. Create a new Level and add a Slot.
3. Verify that the UI allows adding eligible courses to the slot and correctly posts this to the backend.
