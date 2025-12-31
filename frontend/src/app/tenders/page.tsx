'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { tenderApi } from '@/lib/api'
import { TenderCard } from '@/components/TenderCard'
import { Loader2, Filter } from 'lucide-react'

const CATEGORIES = [
  'All Categories',
  'IT & Software',
  'Construction',
  'Healthcare',
  'Education',
  'Transportation',
  'Agriculture',
  'Manufacturing',
  'Energy',
  'Defence',
]

export default function TendersPage() {
  const [page, setPage] = useState(1)
  const [selectedCategory, setSelectedCategory] = useState('All Categories')

  const { data, isLoading } = useQuery({
    queryKey: ['all-tenders', page],
    queryFn: () =>
      tenderApi.search({
        page,
        page_size: 20,
      }),
  })

  const totalPages = data ? Math.ceil(data.total / data.page_size) : 0

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-100 py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-2xl font-bold text-gray-900">Browse Tenders</h1>
          <p className="mt-1 text-gray-600">
            Explore all active government tender opportunities
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white border-b border-gray-100 py-4">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center space-x-2 overflow-x-auto pb-2">
            <Filter className="w-5 h-5 text-gray-400 flex-shrink-0" />
            {CATEGORIES.map((category) => (
              <button
                key={category}
                onClick={() => setSelectedCategory(category)}
                className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors ${
                  selectedCategory === category
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {category}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Results */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-10 h-10 text-primary-600 animate-spin" />
          </div>
        ) : data?.results.length === 0 ? (
          <div className="text-center py-20">
            <p className="text-gray-600">No tenders found.</p>
          </div>
        ) : (
          <>
            <div className="mb-4 text-sm text-gray-600">
              Showing {data?.results.length} of {data?.total} tenders
            </div>

            <div className="grid gap-4">
              {data?.results.map((tender) => (
                <TenderCard key={tender.id} tender={tender} />
              ))}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex justify-center items-center mt-8 space-x-2">
                <button
                  onClick={() => setPage(Math.max(1, page - 1))}
                  disabled={page === 1}
                  className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                >
                  Previous
                </button>
                <span className="px-4 py-2 text-sm text-gray-600">
                  Page {page} of {totalPages}
                </span>
                <button
                  onClick={() => setPage(Math.min(totalPages, page + 1))}
                  disabled={page === totalPages}
                  className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
