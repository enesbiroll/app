import React, { useState, useEffect } from 'react';
import { getVouchers, createVouchers } from '../services/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { toast } from 'sonner';

const Vouchers = () => {
  const [vouchers, setVouchers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [formData, setFormData] = useState({
    voucher_type: 'single_use',
    max_uses: 1,
    quantity: 10,
    time_limit_minutes: null,
    bandwidth_limit: ''
  });

  useEffect(() => {
    fetchVouchers();
  }, []);

  const fetchVouchers = async () => {
    try {
      const data = await getVouchers();
      setVouchers(data);
    } catch (error) {
      toast.error('Failed to load vouchers');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await createVouchers(formData);
      toast.success(`${formData.quantity} vouchers generated successfully`);
      setDialogOpen(false);
      resetForm();
      fetchVouchers();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const resetForm = () => {
    setFormData({
      voucher_type: 'single_use',
      max_uses: 1,
      quantity: 10,
      time_limit_minutes: null,
      bandwidth_limit: ''
    });
  };

  const copyVoucher = (code) => {
    navigator.clipboard.writeText(code);
    toast.success('Voucher code copied');
  };

  const getStatusBadge = (status) => {
    const styles = {
      active: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
      used: 'bg-slate-500/20 text-slate-400 border-slate-500/30',
      expired: 'bg-red-500/20 text-red-400 border-red-500/30',
      revoked: 'bg-amber-500/20 text-amber-400 border-amber-500/30'
    };
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium border ${styles[status] || styles.active}`}>
        {status}
      </span>
    );
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64"><div className="text-slate-400">Loading...</div></div>;
  }

  return (
    <div className="space-y-6" data-testid="vouchers-page">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">Vouchers</h2>
          <p className="text-slate-400">Generate and manage access vouchers</p>
        </div>
        
        <Dialog open={dialogOpen} onOpenChange={(open) => { setDialogOpen(open); if (!open) resetForm(); }}>
          <DialogTrigger asChild>
            <Button className="bg-gradient-to-r from-emerald-500 to-green-500 hover:from-emerald-600 hover:to-green-600">
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
              </svg>
              Generate Vouchers
            </Button>
          </DialogTrigger>
          
          <DialogContent className="bg-slate-800 border-slate-700 text-white max-w-2xl">
            <DialogHeader>
              <DialogTitle className="text-white">Generate New Vouchers</DialogTitle>
            </DialogHeader>
            
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="voucher_type" className="text-slate-200">Voucher Type</Label>
                  <Select value={formData.voucher_type} onValueChange={(value) => setFormData({...formData, voucher_type: value})}>
                    <SelectTrigger className="bg-slate-700/50 border-slate-600 text-white">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent className="bg-slate-800 border-slate-700">
                      <SelectItem value="single_use">Single Use</SelectItem>
                      <SelectItem value="multi_use">Multi Use</SelectItem>
                      <SelectItem value="time_based">Time Based</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="quantity" className="text-slate-200">Quantity</Label>
                  <Input
                    id="quantity"
                    type="number"
                    min="1"
                    max="100"
                    value={formData.quantity}
                    onChange={(e) => setFormData({...formData, quantity: parseInt(e.target.value)})}
                    required
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="max_uses" className="text-slate-200">Max Uses</Label>
                  <Input
                    id="max_uses"
                    type="number"
                    min="1"
                    value={formData.max_uses}
                    onChange={(e) => setFormData({...formData, max_uses: parseInt(e.target.value)})}
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="time_limit" className="text-slate-200">Time Limit (minutes)</Label>
                  <Input
                    id="time_limit"
                    type="number"
                    placeholder="e.g., 60"
                    value={formData.time_limit_minutes || ''}
                    onChange={(e) => setFormData({...formData, time_limit_minutes: e.target.value ? parseInt(e.target.value) : null})}
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="bandwidth_limit" className="text-slate-200">Bandwidth Limit</Label>
                <Input
                  id="bandwidth_limit"
                  placeholder="e.g., 2M/2M"
                  value={formData.bandwidth_limit}
                  onChange={(e) => setFormData({...formData, bandwidth_limit: e.target.value})}
                  className="bg-slate-700/50 border-slate-600 text-white"
                />
              </div>
              
              <div className="flex justify-end space-x-3 pt-4">
                <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }} className="border-slate-600 text-slate-300 hover:bg-slate-700">
                  Cancel
                </Button>
                <Button type="submit" className="bg-gradient-to-r from-emerald-500 to-green-500 hover:from-emerald-600 hover:to-green-600">
                  Generate
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
        <CardHeader>
          <CardTitle className="text-white">All Vouchers ({vouchers.length})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {vouchers.map((voucher) => (
              <div key={voucher.id} className="p-4 bg-slate-700/30 rounded-lg border border-slate-600">
                <div className="flex items-start justify-between mb-3">
                  <code className="text-lg font-bold text-cyan-400 font-mono">{voucher.voucher_code}</code>
                  {getStatusBadge(voucher.status)}
                </div>
                
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Type:</span>
                    <span className="text-slate-200">{voucher.voucher_type}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Uses:</span>
                    <span className="text-slate-200">{voucher.current_uses} / {voucher.max_uses}</span>
                  </div>
                  {voucher.time_limit_minutes && (
                    <div className="flex justify-between">
                      <span className="text-slate-400">Time Limit:</span>
                      <span className="text-slate-200">{voucher.time_limit_minutes} min</span>
                    </div>
                  )}
                  {voucher.bandwidth_limit && (
                    <div className="flex justify-between">
                      <span className="text-slate-400">Bandwidth:</span>
                      <span className="text-slate-200">{voucher.bandwidth_limit}</span>
                    </div>
                  )}
                </div>
                
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => copyVoucher(voucher.voucher_code)}
                  className="w-full mt-3 border-slate-600 text-slate-300 hover:bg-slate-700"
                >
                  Copy Code
                </Button>
              </div>
            ))}
            
            {vouchers.length === 0 && (
              <div className="col-span-full py-12 text-center text-slate-400">No vouchers generated</div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Vouchers;