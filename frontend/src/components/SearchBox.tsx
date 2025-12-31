'use client'

import { useState, FormEvent } from 'react'
import { useRouter } from 'next/navigation'
import { Search, Filter, X } from 'lucide-react'
import clsx from 'clsx'

interface SearchBoxProps {
  initialQuery?: string
  large?: boolean
  showFilters?: boolean
  onSearch?: (query: string, filters: SearchFilters) => void
}

export interface SearchFilters {
  nicCodes?: string[]
  state?: string
  minValue?: number
  maxValue?: number
}

const INDIAN_STATES = [
  'Andhra Pradesh',
  'Arunachal Pradesh',
  'Assam',
  'Bihar',
  'Chhattisgarh',
  'Delhi',
  'Goa',
  'Gujarat',
  'Haryana',
  'Himachal Pradesh',
  'Jharkhand',
  'Karnataka',
  'Kerala',
  'Madhya Pradesh',
  'Maharashtra',
  'Manipur',
  'Meghalaya',
  'Mizoram',
  'Nagaland',
  'Odisha',
  'Punjab',
  'Rajasthan',
  'Sikkim',
  'Tamil Nadu',
  'Telangana',
  'Tripura',
  'Uttar Pradesh',
  'Uttarakhand',
  'West Bengal',
]

export function SearchBox({
  initialQuery = '',
  large = false,
  showFilters = false,
  onSearch,
}: SearchBoxProps) {
  const router = useRouter()
  const [query, setQuery] = useState(initialQuery)
  const [isFilterOpen, setIsFilterOpen] = useState(false)
  const [filters, setFilters] = useState<SearchFilters>({})

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (onSearch) {
      onSearch(query, filters)
    } else {
      const params = new URLSearchParams()
      if (query) params.set('q', query)
      if (filters.state) params.set('state', filters.state)
      if (filters.minValue) params.set('min', filters.minValue.toString())
      if (filters.maxValue) params.set('max', filters.maxValue.toString())
      if (filters.nicCodes?.length) params.set('nic', filters.nicCodes.join(','))
      router.push(`/search?${params.toString()}`)
    }
  }

  const clearFilters = () => {
    setFilters({})
  }

  const hasActiveFilters =
    filters.state || filters.minValue || filters.maxValue || filters.nicCodes?.length

  return (
    <div className="w-full">
      <form onSubmit={handleSubmit}>
        <div
          className={clsx(
            'flex items-center bg-white rounded-xl shadow-md border border-gray-200',
            large ? 'p-2' : 'p-1'
          )}
        >
          <div className="flex-1 flex items-center">
            <Search
              className={clsx(
                'text-gray-400 ml-3',
                large ? 'w-6 h-6' : 'w-5 h-5'
              )}
            />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search tenders... (e.g., 'IT services in Maharashtra' or 'construction contracts')"
              className={clsx(
                'flex-1 border-none outline-none bg-transparent text-gray-900 placeholder-gray-400',
                large ? 'px-4 py-3 text-lg' : 'px-3 py-2'
              )}
            />
          </div>

          {showFilters && (
            <button
              type="button"
              onClick={() => setIsFilterOpen(!isFilterOpen)}
              className={clsx(
                'p-2 rounded-lg transition-colors relative',
                isFilterOpen
                  ? 'bg-primary-100 text-primary-600'
                  : 'text-gray-400 hover:bg-gray-100'
              )}
            >
              <Filter className={large ? 'w-6 h-6' : 'w-5 h-5'} />
              {hasActiveFilters && (
                <span className="absolute top-0 right-0 w-2 h-2 bg-primary-500 rounded-full" />
              )}
            </button>
          )}

          <button
            type="submit"
            className={clsx(
              'btn-primary ml-2',
              large ? 'px-6 py-3 text-lg' : 'px-4 py-2'
            )}
          >
            Search
          </button>
        </div>

        {showFilters && isFilterOpen && (
          <div className="mt-4 p-4 bg-white rounded-xl shadow-md border border-gray-200">
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-medium text-gray-900">Filters</h3>
              {hasActiveFilters && (
                <button
                  type="button"
                  onClick={clearFilters}
                  className="text-sm text-primary-600 hover:text-primary-700 flex items-center"
                >
                  <X className="w-4 h-4 mr-1" />
                  Clear all
                </button>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  State
                </label>
                <select
                  value={filters.state || ''}
                  onChange={(e) =>
                    setFilters({ ...filters, state: e.target.value || undefined })
                  }
                  className="input-field"
                >
                  <option value="">All States</option>
                  {INDIAN_STATES.map((state) => (
                    <option key={state} value={state}>
                      {state}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Min Value (₹)
                </label>
                <input
                  type="number"
                  value={filters.minValue || ''}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      minValue: e.target.value ? Number(e.target.value) : undefined,
                    })
                  }
                  placeholder="e.g., 100000"
                  className="input-field"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Max Value (₹)
                </label>
                <input
                  type="number"
                  value={filters.maxValue || ''}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      maxValue: e.target.value ? Number(e.target.value) : undefined,
                    })
                  }
                  placeholder="e.g., 10000000"
                  className="input-field"
                />
              </div>
            </div>
          </div>
        )}
      </form>
    </div>
  )
}
