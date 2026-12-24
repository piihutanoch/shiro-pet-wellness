import { Link } from 'react-router'

export default function NotFoundPage() {
    return(
        <section>
        <h1 className="text-2xl font-semibold">Page not found</h1>
        <Link to="/dashboard" className="mt-2 inline-block text-emerald-700 underline">
        Go to the dashboard
        </Link>
        </section>
    )
}