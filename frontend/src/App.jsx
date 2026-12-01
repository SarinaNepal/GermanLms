import { Routes, Route } from "react-router-dom"

import Navbar from "./sections/Navbar.jsx"
import Footer from "./sections/Footer.jsx"

import Home from "./pages/Home.jsx"
import Loginpage from "./pages/Loginpage.jsx"
import Registerpage from "./pages/Registerpage.jsx"
import CheckEmailPage from "./pages/CheckEmailPage.jsx"
import VerifyEmailPage from "./pages/VerifyEmailPage.jsx"
import TeachersPage from "./pages/TeachersPage.jsx"

import TeacherDashboard from "./pages/teacher/TeacherDashboard.jsx"
import TeacherProfilePage from "./pages/teacher/TeacherProfilePage.jsx"

import StudentDashboard from "./pages/student/StudentDashboard.jsx"
import StudentProfilePage from "./pages/student/StudentProfilePage.jsx"

import ResourcesPage from "./pages/resources/ResourcesPage.jsx"
import PublicResourcesPage from "./pages/resources/PublicResourcesPage.jsx"
import ResourceDetailPage from "./pages/resources/ResourceDetailPage.jsx"
import UploadResourcePage from "./pages/resources/UploadResourcePage.jsx"

import CoursesPage from "./pages/courses/CoursesPage.jsx"
import CourseDetailPage from "./pages/courses/CourseDetailPage.jsx"
import CreateCoursePage from "./pages/courses/CreateCoursePage.jsx"
import AddLessonPage from "./pages/courses/AddLessonPage.jsx"

import AvailabilityPage from "./pages/scheduling/AvailabilityPage.jsx"
import BookingsPage from "./pages/scheduling/BookingsPage.jsx"
import BookClassPage from "./pages/scheduling/BookClassPage.jsx"

import AdminDashboard from "./pages/admin/AdminDashboard.jsx"
import AdminUsers from "./pages/admin/AdminUsers.jsx"
import AdminTeachers from "./pages/admin/AdminTeachers.jsx"
import AdminCourses from "./pages/admin/AdminCourses.jsx"
import AdminResources from "./pages/admin/AdminResources.jsx"
import AdminBookings from "./pages/admin/AdminBookings.jsx"

import ProtectedRoute from "./components/shared/ProtectedRoute.jsx"

// ✅ FIXED IMPORTS (match your real file names)
import StudentCoursesPage from "./pages/student/StudentCoursesPage.jsx"
import Lessonviewpage from "./pages/student/Lessonviewpage.jsx"
import Studentcertificatespage from "./pages/student/Studentcertificatespage.jsx"

import TeacherPublicProfilePage from "./pages/TeacherPublicProfilePage.jsx"


// Public layout
function PublicLayout({ children }) {
  return (
    <>
      <Navbar />
      {children}
      <Footer />
    </>
  )
}

export default function App() {
  return (
    <Routes>

      {/* Public */}
      <Route path="/" element={<PublicLayout><Home /></PublicLayout>} />
      <Route path="/login" element={<PublicLayout><Loginpage /></PublicLayout>} />
      <Route path="/register" element={<PublicLayout><Registerpage /></PublicLayout>} />
      <Route path="/check-email" element={<PublicLayout><CheckEmailPage /></PublicLayout>} />
      <Route path="/verify-email" element={<PublicLayout><VerifyEmailPage /></PublicLayout>} />
      <Route path="/teachers" element={<PublicLayout><TeachersPage /></PublicLayout>} />
      <Route path="/courses" element={<PublicLayout><CoursesPage /></PublicLayout>} />
      <Route path="/courses/:id" element={<PublicLayout><CourseDetailPage /></PublicLayout>} />
      <Route path="/teachers/:id" element={<PublicLayout><TeacherPublicProfilePage /></PublicLayout>} />

      <Route path="/resources" element={<PublicLayout><PublicResourcesPage /></PublicLayout>} />
      <Route path="/resources/:id" element={<PublicLayout><ResourceDetailPage /></PublicLayout>} />

      {/* Student */}
      <Route path="/student/dashboard" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentDashboard />
        </ProtectedRoute>
      } />

      <Route path="/student/profile" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentProfilePage />
        </ProtectedRoute>
      } />

      <Route path="/student/courses" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentCoursesPage />
        </ProtectedRoute>
      } />

      <Route path="/student/courses/:courseId/lessons/:lessonId" element={
        <ProtectedRoute allowedRoles={['student']}>
          <Lessonviewpage />
        </ProtectedRoute>
      } />

      <Route path="/student/certificates" element={
        <ProtectedRoute allowedRoles={['student']}>
          <Studentcertificatespage />
        </ProtectedRoute>
      } />

      {/* Teacher */}
      <Route path="/teacher/dashboard" element={
        <ProtectedRoute allowedRoles={['teacher']}>
          <TeacherDashboard />
        </ProtectedRoute>
      } />

      <Route path="/teacher/profile" element={
        <ProtectedRoute allowedRoles={['teacher']}>
          <TeacherProfilePage />
        </ProtectedRoute>
      } />

      <Route path="/courses/create" element={
        <ProtectedRoute allowedRoles={['teacher']}>
          <CreateCoursePage />
        </ProtectedRoute>
      } />

      <Route path="/courses/:id/lessons/add" element={
        <ProtectedRoute allowedRoles={['teacher']}>
          <AddLessonPage />
        </ProtectedRoute>
      } />

      {/* Scheduling */}
      <Route path="/scheduling/availability" element={
        <ProtectedRoute allowedRoles={['teacher']}>
          <AvailabilityPage />
        </ProtectedRoute>
      } />

      <Route path="/scheduling/bookings" element={
        <ProtectedRoute allowedRoles={['student', 'teacher']}>
          <BookingsPage />
        </ProtectedRoute>
      } />

      <Route path="/scheduling/book" element={
        <ProtectedRoute allowedRoles={['student']}>
          <BookClassPage />
        </ProtectedRoute>
      } />

      {/* Resources */}
      <Route path="/resources/browse" element={
        <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
          <ResourcesPage />
        </ProtectedRoute>
      } />

      <Route path="/resources/upload" element={
        <ProtectedRoute allowedRoles={['teacher', 'admin']}>
          <UploadResourcePage />
        </ProtectedRoute>
      } />

      {/* Admin */}
      <Route path="/admin/dashboard" element={
        <ProtectedRoute allowedRoles={['admin']}>
          <AdminDashboard />
        </ProtectedRoute>
      } />

      <Route path="/admin/users" element={
        <ProtectedRoute allowedRoles={['admin']}>
          <AdminUsers />
        </ProtectedRoute>
      } />

      <Route path="/admin/teachers" element={
        <ProtectedRoute allowedRoles={['admin']}>
          <AdminTeachers />
        </ProtectedRoute>
      } />

      <Route path="/admin/courses" element={
        <ProtectedRoute allowedRoles={['admin']}>
          <AdminCourses />
        </ProtectedRoute>
      } />

      <Route path="/admin/resources" element={
        <ProtectedRoute allowedRoles={['admin']}>
          <AdminResources />
        </ProtectedRoute>
      } />

      <Route path="/admin/bookings" element={
        <ProtectedRoute allowedRoles={['admin']}>
          <AdminBookings />
        </ProtectedRoute>
      } />

    </Routes>
  )
}