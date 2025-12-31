'use client'

import Link from 'next/link'
import { SearchBox } from '@/components/SearchBox'
import { FileText, Search, Sparkles, Shield, ArrowRight, Building2 } from 'lucide-react'

const features = [
  {
    icon: Search,
    title: 'Smart Search',
    description:
      'Natural language search powered by AI. Just describe what you\'re looking for and find relevant tenders instantly.',
  },
  {
    icon: Sparkles,
    title: 'AI-Powered Matching',
    description:
      'Get personalized tender recommendations based on your business profile and NIC code classification.',
  },
  {
    icon: FileText,
    title: 'Deep Analysis',
    description:
      'AI-assisted opportunity analysis helps you understand requirements, eligibility, and competition.',
  },
  {
    icon: Shield,
    title: 'Stay Compliant',
    description:
      'Track deadlines, EMD requirements, and eligibility criteria to avoid swift rejections.',
  },
]

const stats = [
  { value: '₹183B+', label: 'Annual Contract Value' },
  { value: '1000+', label: 'Active Tenders' },
  { value: '28+', label: 'States Covered' },
  { value: '100+', label: 'NIC Categories' },
]

export default function HomePage() {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-600 to-primary-800 text-white">
        <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10" />
        <div className="relative max-w-7xl mx-auto px-4 py-20 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto">
            <h1 className="text-4xl md:text-5xl font-bold mb-6">
              Win More Government Contracts with AI
            </h1>
            <p className="text-xl text-primary-100 mb-8">
              TenderDoot helps you discover Indian government tenders that match your
              business strengths. Find, analyze, and win contracts worth ₹183B annually.
            </p>
            <div className="max-w-2xl mx-auto">
              <SearchBox large showFilters />
            </div>
            <p className="mt-4 text-sm text-primary-200">
              Try: "IT services in Maharashtra" or "construction contracts Delhi"
            </p>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="bg-white border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat) => (
              <div key={stat.label} className="text-center">
                <div className="text-3xl md:text-4xl font-bold text-primary-600">
                  {stat.value}
                </div>
                <div className="text-sm text-gray-600 mt-1">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">
              Navigate Government Tenders with Confidence
            </h2>
            <p className="mt-4 text-lg text-gray-600">
              Our AI-powered platform simplifies the complex world of government contracting
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature) => (
              <div key={feature.title} className="card">
                <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4">
                  <feature.icon className="w-6 h-6 text-primary-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-gray-600 text-sm">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">How It Works</h2>
            <p className="mt-4 text-lg text-gray-600">
              Three simple steps to find your next government contract
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-600 rounded-full flex items-center justify-center mx-auto mb-4 text-white text-2xl font-bold">
                1
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Create Your Profile
              </h3>
              <p className="text-gray-600">
                Enter your business details and NIC code to help us understand your
                capabilities and specializations.
              </p>
            </div>

            <div className="text-center">
              <div className="w-16 h-16 bg-primary-600 rounded-full flex items-center justify-center mx-auto mb-4 text-white text-2xl font-bold">
                2
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Search & Discover
              </h3>
              <p className="text-gray-600">
                Use natural language to search or browse by category. Our AI finds
                the most relevant opportunities for you.
              </p>
            </div>

            <div className="text-center">
              <div className="w-16 h-16 bg-primary-600 rounded-full flex items-center justify-center mx-auto mb-4 text-white text-2xl font-bold">
                3
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Analyze & Apply
              </h3>
              <p className="text-gray-600">
                Get AI-powered analysis of requirements, eligibility, and competition
                to make informed decisions.
              </p>
            </div>
          </div>

          <div className="text-center mt-12">
            <Link
              href="/auth/register"
              className="btn-primary inline-flex items-center text-lg px-8 py-3"
            >
              Get Started Free
              <ArrowRight className="ml-2 w-5 h-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-br from-gray-900 to-gray-800 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <Building2 className="w-16 h-16 mx-auto mb-6 text-primary-400" />
          <h2 className="text-3xl font-bold mb-4">
            Ready to Win Your Next Government Contract?
          </h2>
          <p className="text-lg text-gray-300 mb-8 max-w-2xl mx-auto">
            Join thousands of businesses using TenderDoot to find and win government
            tenders across India. Start discovering opportunities today.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/search"
              className="btn-primary inline-flex items-center justify-center text-lg px-8 py-3"
            >
              Search Tenders
              <Search className="ml-2 w-5 h-5" />
            </Link>
            <Link
              href="/auth/register"
              className="bg-white text-gray-900 hover:bg-gray-100 font-medium py-3 px-8 rounded-lg transition-colors inline-flex items-center justify-center text-lg"
            >
              Create Free Account
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-100 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                <FileText className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold text-gray-900">TenderDoot</span>
            </div>
            <div className="text-sm text-gray-600">
              © 2024 TenderDoot. AI-powered government tender discovery for India.
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
