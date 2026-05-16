import { Outlet } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sidebar } from './Sidebar'
import { TopBar } from './TopBar'

export function Layout() {
  return (
    <motion.div
      className="flex h-screen overflow-hidden bg-[#0b1120]"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <Sidebar />
      <main className="flex flex-1 flex-col overflow-hidden">
        <TopBar />
        <Outlet />
      </main>
    </motion.div>
  )
}
