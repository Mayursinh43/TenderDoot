'use client'

import Link from 'next/link'
import { Calendar, MapPin, Building2, IndianRupee, Clock, Tag } from 'lucide-react'
import { format, formatDistanceToNow, isPast } from 'date-fns'
import type { Tender } from '@/lib/api'
import clsx from 'clsx'

interface TenderCardProps {
  tender: Tender
  showMatchScore?: boolean
}

export function TenderCard({ tender, showMatchScore = false }: TenderCardProps) {
  const deadline = tender.submission_deadline
    ? new Date(tender.submission_deadline)
    : null
  const isExpired = deadline ? isPast(deadline) : false
  const daysLeft = deadline
    ? Math.ceil((deadline.getTime() - Date.now()) / (1000 * 60 * 60 * 24))
    : null

  const formatValue = (value: number) => {
    if (value >= 10000000) {
      return `₹${(value / 10000000).toFixed(2)} Cr`
    } else if (value >= 100000) {
      return `₹${(value / 100000).toFixed(2)} L`
    }
    return `₹${value.toLocaleString('en-IN')}`
  }

  return (
    <Link href={`/tenders/${tender.id}`}>
      <div className="card hover:shadow-lg transition-shadow cursor-pointer">
        <div className="flex justify-between items-start mb-3">
          <div className="flex-1 pr-4">
            <h3 className="text-lg font-semibold text-gray-900 line-clamp-2 hover:text-primary-600 transition-colors">
              {tender.title}
            </h3>
            {tender.organization && (
              <div className="flex items-center mt-1 text-sm text-gray-600">
                <Building2 className="w-4 h-4 mr-1" />
                <span className="line-clamp-1">{tender.organization}</span>
              </div>
            )}
          </div>

          {showMatchScore && tender.match_score !== undefined && (
            <div
              className={clsx(
                'px-3 py-1 rounded-full text-sm font-medium',
                tender.match_score >= 0.8
                  ? 'bg-green-100 text-green-700'
                  : tender.match_score >= 0.6
                  ? 'bg-yellow-100 text-yellow-700'
                  : 'bg-gray-100 text-gray-600'
              )}
            >
              {Math.round(tender.match_score * 100)}% Match
            </div>
          )}
        </div>

        {tender.summary && (
          <p className="text-sm text-gray-600 line-clamp-2 mb-3">{tender.summary}</p>
        )}

        <div className="flex flex-wrap gap-2 mb-4">
          {tender.nic_code && (
            <span className="badge-info">
              <Tag className="w-3 h-3 mr-1" />
              NIC: {tender.nic_code}
            </span>
          )}
          {tender.tender_type && (
            <span className="badge bg-purple-100 text-purple-800">
              {tender.tender_type}
            </span>
          )}
          {tender.category && (
            <span className="badge bg-gray-100 text-gray-700">{tender.category}</span>
          )}
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
          {tender.estimated_value && (
            <div className="flex items-center text-gray-600">
              <IndianRupee className="w-4 h-4 mr-1 text-green-600" />
              <span>{formatValue(tender.estimated_value)}</span>
            </div>
          )}

          {tender.state && (
            <div className="flex items-center text-gray-600">
              <MapPin className="w-4 h-4 mr-1 text-blue-600" />
              <span>{tender.state}</span>
            </div>
          )}

          {deadline && (
            <div
              className={clsx(
                'flex items-center',
                isExpired
                  ? 'text-red-600'
                  : daysLeft !== null && daysLeft <= 7
                  ? 'text-orange-600'
                  : 'text-gray-600'
              )}
            >
              <Calendar className="w-4 h-4 mr-1" />
              <span>{format(deadline, 'dd MMM yyyy')}</span>
            </div>
          )}

          {deadline && !isExpired && daysLeft !== null && (
            <div
              className={clsx(
                'flex items-center',
                daysLeft <= 3
                  ? 'text-red-600 font-medium'
                  : daysLeft <= 7
                  ? 'text-orange-600'
                  : 'text-gray-600'
              )}
            >
              <Clock className="w-4 h-4 mr-1" />
              <span>
                {daysLeft <= 0 ? 'Today' : `${daysLeft} days left`}
              </span>
            </div>
          )}
        </div>

        {tender.match_reasons && tender.match_reasons.length > 0 && (
          <div className="mt-3 pt-3 border-t border-gray-100">
            <div className="flex flex-wrap gap-2">
              {tender.match_reasons.map((reason, idx) => (
                <span
                  key={idx}
                  className="text-xs text-primary-600 bg-primary-50 px-2 py-1 rounded"
                >
                  {reason}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </Link>
  )
}
