'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import { tenderApi, type Tender } from '@/lib/api'
import { SearchBox, type SearchFilters } from '@/components/SearchBox'
import { TenderCard } from '@/components/TenderCard'
import { Loader2, AlertCircle, FileQuestion } from 'lucide-react'

export default function SearchPage() {
  const searchParams = useSearchParams()
  const initialQuery = searchParams.get('q') || ''
  const initialState = searchParams.get('state') || ''
  const initialMin = searchParams.get('min')
  const initialMax = searchParams.get('max')
  const initialNic = searchParams.get('nic')

  const [searchQuery, setSearchQuery] = useState(initialQuery)
  const [filters, setFilters] = useState<SearchFilters>({
    state: initialState || undefined,
    minValue: initialMin ? Number(initialMin) : undefined,
    maxValue: initialMax ? Number(initialMax) : undefined,
    nicCodes: initialNic ? initialNic.split(',') : undefined,
  })
  const [page, setPage] = useState(1)

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['tenders', searchQuery, filters, page],
    queryFn: () =>
      tenderApi.search({
        query: searchQuery || undefined,
        state: filters.state,
        min_value: filters.minValue,
        max_value: filters.maxValue,
        nic_codes: filters.nicCodes?.join(','),
        page,
        page_size: 20,
      }),
    enabled: true,
  })

  const handleSearch = (query: string, newFilters: SearchFilters) => {
    setSearchQuery(query)
    setFilters(newFilters)
    setPage(1)
  }

  const totalPages = data ? Math.ceil(data.total / data.page_size) : 0

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Search Header */}
      <div className="bg-white border-b border-gray-100 py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Search Tenders</h1>
          <SearchBox
            initialQuery={searchQuery}
            showFilters
            onSearch={handleSearch}
          />
        </div>
      </div>

      {/* Results */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Query Interpretation */}
        {data?.query_interpretation && (
          <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-100">
            <p className="text-sm text-blue-800">{data.query_interpretation}</p>
          </div>
        )}

        {/* Results Header */}
        <div className="flex justify-between items-center mb-6">
          <div>
            {data && (
              <p className="text-gray-600">
                Found <span className="font-semibold">{data.total}</span> tenders
                {searchQuery && (
                  <span>
                    {' '}
                    for "<span className="font-medium">{searchQuery}</span>"
                  </span>
                )}
              </p>
            )}
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex flex-col items-center justify-center py-20">
            <Loader2 className="w-10 h-10 text-primary-600 animate-spin mb-4" />
            <p className="text-gray-600">Searching tenders...</p>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="flex flex-col items-center justify-center py-20">
            <AlertCircle className="w-12 h-12 text-red-500 mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Search Failed
            </h3>
            <p className="text-gray-600 mb-4">
              We couldn't complete your search. Please try again.
            </p>
            <button onClick={() => refetch()} className="btn-primary">
              Try Again
            </button>
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && data?.results.length === 0 && (
          <div className="flex flex-col items-center justify-center py-20">
            <FileQuestion className="w-12 h-12 text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              No Tenders Found
            </h3>
            <p className="text-gray-600 text-center max-w-md">
              We couldn't find any tenders matching your search criteria. Try
              adjusting your filters or using different keywords.
            </p>
          </div>
        )}

        {/* Results Grid */}
        {!isLoading && !error && data && data.results.length > 0 && (
          <>
            <div className="grid gap-4">
              {data.results.map((tender: Tender) => (
                <TenderCard key={tender.id} tender={tender} showMatchScore />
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
